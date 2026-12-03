import unittest

from stressbuddy.generators import gen_array, render_array
from stressbuddy.runner import compile_cpp
from stressbuddy.shrink import candidates, shrink
from stressbuddy.stress import find_failure


def build(path, name):
    c = compile_cpp(path, out_name=name)
    assert c.ok, c.error
    return c.binary


class TestCandidates(unittest.TestCase):
    """Pure logic, no C++ involved."""

    def test_candidates_respect_min_len_and_differ(self):
        vals = [3, -2, 5, 1, 7]
        for _label, cand in candidates(vals, min_len=2):
            self.assertGreaterEqual(len(cand), 2)
            self.assertNotEqual(cand, vals)

    def test_zero_values_are_not_reduced(self):
        self.assertEqual(list(candidates([0, 0], min_len=2)), [])

    def test_single_element_can_only_change_value(self):
        for _label, cand in candidates([9], min_len=1):
            self.assertEqual(len(cand), 1)


class TestShrink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sum_brute = build("examples/sum_brute.cpp", "t_sum_brute")
        cls.skip5 = build("examples/sum_skip5.cpp", "t_skip5")
        cls.crash = build("examples/sum_crash.cpp", "t_crash")

    def test_wrong_answer_shrinks_to_two_elements(self):
        gen = lambda rng: gen_array(rng, max_n=20)
        f = find_failure(self.skip5, self.sum_brute, gen, iterations=500)
        self.assertIsNotNone(f)
        values = [int(t) for t in f.input_text.split()[1:]]
        r = shrink(self.skip5, self.sum_brute, values, "wrong_answer", render_array)
        self.assertEqual(r.values, [0, 5])

    def test_crash_keeps_n_equal_3_and_zeroes_values(self):
        r = shrink(self.crash, self.sum_brute, [-3, 1, 5], "runtime_error", render_array)
        self.assertEqual(r.values, [0, 0, 0])

    def test_never_changes_failure_kind(self):
        # Asking to shrink a "timeout" on a program that only ever gives
        # wrong answers must change nothing: no candidate keeps that kind.
        r = shrink(self.skip5, self.sum_brute, [1, 5], "timeout", render_array)
        self.assertEqual(r.values, [1, 5])
        self.assertEqual(r.steps, 0)


if __name__ == "__main__":
    unittest.main()
