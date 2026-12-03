import random
import unittest

from stressbuddy.generators import (FORMATS, gen_multi, parse_multi,
                                    render_multi)
from stressbuddy.runner import compile_cpp
from stressbuddy.shrink import shrink
from stressbuddy.stress import find_failure


def build(path, name):
    c = compile_cpp(path, out_name=name)
    assert c.ok, c.error
    return c.binary


class TestMultiPure(unittest.TestCase):
    def test_roundtrip(self):
        tests = [[1, -2], [5], [0, 0, 3]]
        self.assertEqual(parse_multi(render_multi(tests)), tests)

    def test_generator_output_parses_back(self):
        for seed in range(200):
            text = gen_multi(random.Random(seed))
            self.assertEqual(render_multi(parse_multi(text)), text)

    def test_candidates_never_make_an_empty_test_or_zero_tests(self):
        _, _, cands = FORMATS["multi"]
        for _label, cand in cands([[3, 1], [4], [2, 2, 2]], 1):
            self.assertGreaterEqual(len(cand), 1)
            for t in cand:
                self.assertGreaterEqual(len(t), 1)


class TestMultiWithCpp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sol = build("examples/maxeach_sol.cpp", "t_me_sol")
        cls.brute = build("examples/maxeach_brute.cpp", "t_me_brute")

    def test_shrinks_to_two_single_element_tests(self):
        gen = lambda rng: gen_multi(rng, max_n=6, max_t=6)
        f = find_failure(self.sol, self.brute, gen, iterations=500)
        self.assertIsNotNone(f)
        parse, render, cands = FORMATS["multi"]
        r = shrink(self.sol, self.brute, parse(f.input_text),
                   "wrong_answer", render, candidates_fn=cands)
        self.assertEqual(len(r.values), 2)
        self.assertTrue(all(len(t) == 1 for t in r.values))


if __name__ == "__main__":
    unittest.main()
