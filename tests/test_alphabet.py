import random
import unittest

from stressbuddy.generators import gen_multistr, parse_multistr
from stressbuddy.shrink import multi_candidates, string_candidates


class TestAlphabetAndMinLen(unittest.TestCase):
    def test_generator_uses_alphabet_and_min_len(self):
        for seed in range(200):
            tests = parse_multistr(gen_multistr(random.Random(seed), max_n=8,
                                                alphabet="01", min_n=3))
            for t in tests:
                self.assertTrue(3 <= len(t) <= 8 and set(t) <= {"0", "1"}, t)

    def test_shrinker_stays_in_alphabet(self):
        for _label, cand in string_candidates(list("1011"), 1, "01"):
            self.assertTrue(set(cand) <= {"0", "1"}, cand)

    def test_letter_moves_toward_first_letter(self):
        self.assertEqual([c for _l, c in string_candidates(list("1"), 1, "01")],
                         [["0"]])
        self.assertEqual(list(string_candidates(list("0"), 1, "01")), [])

    def test_inner_min_length_respected(self):
        fn = multi_candidates(string_candidates, inner_min=3)
        for _label, cand in fn([list("010"), list("1110")], 1, "01"):
            self.assertGreaterEqual(len(cand), 1)
            for t in cand:
                self.assertGreaterEqual(len(t), 3, cand)


if __name__ == "__main__":
    unittest.main()
