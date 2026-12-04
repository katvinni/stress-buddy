import random
import unittest

from stressbuddy.generators import FORMATS, gen_multi, parse_multi
from stressbuddy.shrink import candidates


class TestValueRange(unittest.TestCase):
    def test_values_never_go_below_target(self):
        for _label, cand in candidates([5, 3, 9], min_len=1, target=1):
            self.assertTrue(all(v >= 1 for v in cand), cand)

    def test_value_at_target_is_not_changed(self):
        self.assertEqual(list(candidates([1, 1], min_len=2, target=1)), [])

    def test_multi_candidates_respect_target(self):
        _, _, cands = FORMATS["multi"]
        for _label, cand in cands([[4, 2], [7]], 1, 1):
            for t in cand:
                self.assertTrue(all(v >= 1 for v in t), cand)

    def test_generator_respects_range(self):
        for seed in range(200):
            tests = parse_multi(gen_multi(random.Random(seed), lo=1, hi=10))
            for t in tests:
                self.assertTrue(all(1 <= v <= 10 for v in t))


if __name__ == "__main__":
    unittest.main()
