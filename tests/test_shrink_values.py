import unittest

from stressbuddy.shrink import candidates


class TestValueCandidates(unittest.TestCase):
    def test_large_value_can_drop_by_a_fraction(self):
        cands = [c for _l, c in candidates([10], 1, 1)]
        self.assertIn([6], cands)

    def test_all_candidates_stay_in_range_and_differ(self):
        for _l, c in candidates([10, 7], 2, 1):
            self.assertTrue(all(v >= 1 for v in c))
            self.assertNotEqual(c, [10, 7])


if __name__ == "__main__":
    unittest.main()
