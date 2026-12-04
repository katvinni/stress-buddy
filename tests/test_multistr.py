import random
import unittest

from stressbuddy.generators import (FORMATS, gen_multistr, parse_multistr,
                                    render_multistr)
from stressbuddy.runner import compile_cpp
from stressbuddy.shrink import shrink
from stressbuddy.stress import find_failure


def build(path, name):
    c = compile_cpp(path, out_name=name)
    assert c.ok, c.error
    return c.binary


class TestMultiStrPure(unittest.TestCase):
    def test_roundtrip(self):
        tests = [list("ab"), list("c"), list("aab")]
        self.assertEqual(parse_multistr(render_multistr(tests)), tests)

    def test_generator_output_parses_back(self):
        for seed in range(200):
            text = gen_multistr(random.Random(seed))
            self.assertEqual(render_multistr(parse_multistr(text)), text)

    def test_candidates_keep_every_string_nonempty(self):
        _, _, cands = FORMATS["multistr"]
        for _label, cand in cands([list("ab"), list("c"), list("bca")], 1):
            self.assertGreaterEqual(len(cand), 1)
            for t in cand:
                self.assertGreaterEqual(len(t), 1)


class TestMultiStrWithCpp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sol = build("examples/counta_sol.cpp", "t_ca_sol")
        cls.brute = build("examples/counta_brute.cpp", "t_ca_brute")

    def test_shrinks_to_two_single_char_tests(self):
        gen = lambda rng: gen_multistr(rng, max_n=6, max_t=6)
        f = find_failure(self.sol, self.brute, gen, iterations=500)
        self.assertIsNotNone(f)
        parse, render, cands = FORMATS["multistr"]
        r = shrink(self.sol, self.brute, parse(f.input_text),
                   "wrong_answer", render, candidates_fn=cands)
        self.assertEqual(len(r.values), 2)
        self.assertTrue(all(len(t) == 1 for t in r.values))


if __name__ == "__main__":
    unittest.main()
