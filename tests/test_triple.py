import random
import unittest

from stressbuddy.generators import (FORMATS, gen_triples, parse_triples,
                                    render_triples)


class TestTriple(unittest.TestCase):
    def test_roundtrip(self):
        tests = [[1, 2, 3], [0, 0, 7]]
        self.assertEqual(parse_triples(render_triples(tests)), tests)

    def test_generator_shape_and_range(self):
        for seed in range(200):
            tests = parse_triples(gen_triples(random.Random(seed), max_n=5, lo=0, hi=20))
            self.assertTrue(1 <= len(tests) <= 5)
            for t in tests:
                self.assertEqual(len(t), 3)
                self.assertTrue(all(0 <= v <= 20 for v in t))

    def test_candidates_never_break_a_triple(self):
        _, _, cands = FORMATS["triple"]
        found = list(cands([[5, 9, 2], [3, 3, 8]], 1, 0))
        self.assertTrue(found)
        for _label, cand in found:
            self.assertGreaterEqual(len(cand), 1)
            for t in cand:
                self.assertEqual(len(t), 3, cand)
                self.assertTrue(all(v >= 0 for v in t))

    def test_whole_tests_can_be_removed(self):
        _, _, cands = FORMATS["triple"]
        self.assertTrue(any(len(c) == 1 for _l, c in cands([[5, 9, 2], [3, 3, 8]], 1, 0)))


if __name__ == "__main__":
    unittest.main()
