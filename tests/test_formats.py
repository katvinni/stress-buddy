import random
import unittest

from stressbuddy.generators import (FORMATS, gen_perm, gen_string,
                                    parse_perm, parse_string,
                                    render_perm, render_string)
from stressbuddy.runner import compile_cpp
from stressbuddy.shrink import perm_candidates, relabel, shrink
from stressbuddy.stress import find_failure


def build(path, name):
    c = compile_cpp(path, out_name=name)
    assert c.ok, c.error
    return c.binary


class TestFormatsPure(unittest.TestCase):
    """No C++ involved."""

    def test_gen_perm_is_always_a_permutation(self):
        for seed in range(300):
            p = parse_perm(gen_perm(random.Random(seed), max_n=8))
            self.assertEqual(sorted(p), list(range(1, len(p) + 1)))

    def test_roundtrips(self):
        self.assertEqual(parse_perm(render_perm([3, 1, 2])), [3, 1, 2])
        self.assertEqual(parse_string(render_string(list("abca"))), list("abca"))

    def test_relabel(self):
        self.assertEqual(relabel([7, 2, 9]), [2, 1, 3])

    def test_perm_candidates_stay_valid_permutations(self):
        for _label, cand in perm_candidates([4, 2, 5, 1, 3], min_len=1):
            self.assertEqual(sorted(cand), list(range(1, len(cand) + 1)))

    def test_string_generator_uses_small_alphabet(self):
        for seed in range(100):
            self.assertLessEqual(set(parse_string(gen_string(random.Random(seed)))), set("abc"))


class TestFormatsWithCpp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d_sol = build("examples/descents_sol.cpp", "t_d_sol")
        cls.d_brute = build("examples/descents_brute.cpp", "t_d_brute")
        cls.p_sol = build("examples/palin_sol.cpp", "t_p_sol")
        cls.p_brute = build("examples/palin_brute.cpp", "t_p_brute")

    def test_perm_shrinks_to_2_1(self):
        gen = lambda rng: gen_perm(rng, max_n=8)
        f = find_failure(self.d_sol, self.d_brute, gen, iterations=500)
        self.assertIsNotNone(f)
        r = shrink(self.d_sol, self.d_brute, parse_perm(f.input_text),
                   "wrong_answer", render_perm, candidates_fn=perm_candidates)
        self.assertEqual(r.values, [2, 1])

    def test_string_shrinks_to_two_different_letters(self):
        gen = lambda rng: gen_string(rng, max_n=8)
        f = find_failure(self.p_sol, self.p_brute, gen, iterations=500)
        self.assertIsNotNone(f)
        parse, render, cands = FORMATS["string"]
        r = shrink(self.p_sol, self.p_brute, parse(f.input_text),
                   "wrong_answer", render, candidates_fn=cands)
        self.assertEqual(len(r.values), 2)
        self.assertNotEqual(r.values[0], r.values[1])


if __name__ == "__main__":
    unittest.main()
