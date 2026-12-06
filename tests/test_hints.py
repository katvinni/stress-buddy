import unittest

from stressbuddy.hints import get_hints


def hints(kind="wrong_answer", gen="array", values=None, sol="", brute="",
          err="", detail="", minimal=True):
    return " | ".join(get_hints(kind, gen, values or [], sol, brute,
                                err, detail, minimal)).lower()


class TestHints(unittest.TestCase):
    def test_n1_and_initial_value(self):
        h = hints(values=[-1], sol="0", brute="-1")
        self.assertIn("n=1", h)
        self.assertIn("initial value", h)

    def test_off_by_one(self):
        h = hints(values=[1, 2, 3], sol="3", brute="2")   # only the weak rule fires\n        self.assertIn("off-by-one", h)

    def test_equal_values(self):
        self.assertIn("equal", hints(values=[3, 3], sol="1", brute="6"))

    def test_overflow(self):
        h = hints(values=[2000000000, 2000000000],
                  sol="-294967296", brute="4000000000")
        self.assertIn("overflow", h)

    def test_state_not_reset(self):
        h = hints(gen="multi", values=[[0], [-1]], sol="0\n0", brute="0\n-1")
        self.assertIn("not reset", h)

    def test_not_minimal_skips_shape_hints(self):
        h = hints(values=[-1], sol="0", brute="-1", minimal=False)
        self.assertNotIn("n=1", h)

    def test_missing_and_extra_output(self):
        self.assertIn("nothing", hints(values=[1, 2, 3], sol="", brute="5"))
        self.assertIn("token", hints(values=[1, 2, 3], sol="1 2", brute="1"))

    def test_sigsegv(self):
        h = hints(kind="runtime_error", values=[0, 0, 0], detail="killed by SIGSEGV")
        self.assertIn("out of range", h)

    def test_sigfpe(self):
        h = hints(kind="runtime_error", values=[0, 0], detail="killed by SIGFPE")
        self.assertIn("division", h)

    def test_sigabrt_out_of_range(self):
        h = hints(kind="runtime_error", values=[1, 2], detail="killed by SIGABRT",
                  err="terminate called after throwing an instance of 'std::out_of_range'")
        self.assertIn("out_of_range", h)

    def test_timeout_tiny_is_infinite_loop(self):
        self.assertIn("infinite loop", hints(kind="timeout", values=[1, 2, 3, 4]))

    def test_timeout_large_is_complexity(self):
        self.assertIn("complexity", hints(kind="timeout", values=list(range(50))))

    def test_letter_case(self):
        self.assertIn("letter case", hints(gen="string", values=list("ab"),
                                           sol="yes", brute="YES"))

    def test_fallback_when_no_rule_matches(self):
        self.assertIn("trace", hints(values=[1, 2, 3], sol="7", brute="9"))


if __name__ == "__main__":
    unittest.main()
