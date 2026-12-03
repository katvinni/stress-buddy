import unittest

from stressbuddy.generators import gen_array
from stressbuddy.runner import compile_cpp
from stressbuddy.stress import BruteForceError, find_failure


def build(path, name):
    c = compile_cpp(path, out_name=name)
    assert c.ok, c.error
    return c.binary


class TestStress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sum_brute = build("examples/sum_brute.cpp", "t_sum_brute")
        cls.crash = build("examples/sum_crash.cpp", "t_crash")
        cls.hang = build("examples/sum_hang.cpp", "t_hang")
        cls.ms_sol = build("examples/maxsub_sol.cpp", "t_ms_sol")
        cls.ms_brute = build("examples/maxsub_brute.cpp", "t_ms_brute")

    def test_identical_programs_pass(self):
        f = find_failure(self.sum_brute, self.sum_brute, gen_array, iterations=50)
        self.assertIsNone(f)

    def test_wrong_answer_found(self):
        f = find_failure(self.ms_sol, self.ms_brute, gen_array, iterations=200)
        self.assertEqual(f.verdict.kind, "wrong_answer")

    def test_crash_found(self):
        f = find_failure(self.crash, self.sum_brute, gen_array, iterations=200)
        self.assertEqual(f.verdict.kind, "runtime_error")
        self.assertIn("SIGSEGV", f.verdict.detail)

    def test_hang_found(self):
        f = find_failure(self.hang, self.sum_brute, gen_array,
                         iterations=200, timeout=0.5)
        self.assertEqual(f.verdict.kind, "timeout")

    def test_broken_brute_is_a_tool_error(self):
        with self.assertRaises(BruteForceError):
            find_failure(self.sum_brute, self.crash, gen_array, iterations=200)


if __name__ == "__main__":
    unittest.main()
