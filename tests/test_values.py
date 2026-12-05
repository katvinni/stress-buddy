import random
import unittest

from stressbuddy.generators import (FORMATS, gen_array, gen_multi,
                                    parse_array, parse_multi)
from stressbuddy.shrink import candidates


class TestAllowedValues(unittest.TestCase):
    def test_old_seeds_unchanged_without_values(self):
        # Recorded earlier: seed 42 gave this array before --values existed.
        self.assertEqual(gen_array(random.Random(42)), "6\n-4 -5 -1 -2 -2 -3\n")

    def test_generators_use_only_allowed_values(self):
        for seed in range(200):
            self.assertTrue(set(parse_array(
                gen_array(random.Random(seed), values=[-1, 1]))) <= {-1, 1})
            for t in parse_multi(gen_multi(random.Random(seed), values=[-1, 1])):
                self.assertTrue(set(t) <= {-1, 1})

    def test_shrinker_never_leaves_allowed_values(self):
        for _label, cand in candidates([1, -1, 1], 1, [-1, 1]):
            self.assertTrue(set(cand) <= {-1, 1}, cand)

    def test_value_change_prefers_simpler_allowed_value(self):
        self.assertEqual([c for _l, c in candidates([1, -1, 1], 3, [-1, 1])],
                         [[1, 1, 1]])

    def test_multi_candidates_respect_allowed_values(self):
        _, _, cands = FORMATS["multi"]
        for _label, cand in cands([[1, -1], [-1]], 1, [-1, 1]):
            for t in cand:
                self.assertTrue(set(t) <= {-1, 1}, cand)


if __name__ == "__main__":
    unittest.main()
