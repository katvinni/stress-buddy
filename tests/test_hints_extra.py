import unittest

from stressbuddy.hints import get_hints


class TestOffByOneTightened(unittest.TestCase):
    def test_initial_value_rule_beats_off_by_one(self):
        h = " ".join(get_hints("wrong_answer", "array", [-1], "0", "-1")).lower()
        self.assertIn("initial value", h)
        self.assertNotIn("off-by-one", h)


if __name__ == "__main__":
    unittest.main()
