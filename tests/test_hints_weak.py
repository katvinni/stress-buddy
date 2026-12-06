import unittest

from stressbuddy.hints import get_hints


def hints(kind="wrong_answer", gen="array", values=None, sol="", brute=""):
    return " | ".join(get_hints(kind, gen, values or [], sol, brute)).lower()


class TestWeakHints(unittest.TestCase):
    def test_weak_only_is_labelled(self):
        h = hints(values=[1, 2, 3], sol="3", brute="2")
        self.assertIn("weak guess", h)
        self.assertIn("off-by-one", h)

    def test_strong_hint_hides_weak_ones(self):
        h = hints(gen="perm", values=[2, 1], sol="0", brute="1")
        self.assertIn("print 0 but", h)
        self.assertNotIn("off-by-one", h)
        self.assertNotIn("weak guess", h)

    def test_equal_values_hint_is_reworded(self):
        h = hints(values=[3, 3], sol="1", brute="6")
        self.assertIn("weak guess", h)
        self.assertIn("equal", h)
        self.assertNotIn("versus", h)

    def test_crash_hints_are_never_weak(self):
        h = " ".join(get_hints("runtime_error", "array", [0, 0, 0],
                               detail="killed by SIGSEGV")).lower()
        self.assertNotIn("weak guess", h)


if __name__ == "__main__":
    unittest.main()
