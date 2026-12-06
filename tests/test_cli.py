import io
import unittest
from contextlib import redirect_stdout

from stressbuddy.cli import main


def run_cli(*args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(list(args))
    return code, buf.getvalue()


class TestCli(unittest.TestCase):
    def test_failure_report_has_all_sections(self):
        code, out = run_cli("examples/maxsub_sol.cpp", "examples/maxsub_brute.cpp",
                            "--quiet")
        self.assertEqual(code, 1)
        for needle in ("WRONG ANSWER", "Minimal input:", "Your solution printed:",
                       "Brute force printed:", "Hints (", "Summary:", "local minimum"):
            self.assertIn(needle, out)
        self.assertNotIn("\033[", out)   # redirected output has no colour codes

    def test_no_failure_exits_zero(self):
        code, out = run_cli("examples/maxsub_brute.cpp", "examples/maxsub_brute.cpp",
                            "-n", "20")
        self.assertEqual(code, 0)
        self.assertIn("No failure", out)

    def test_compile_error_exits_two(self):
        code, out = run_cli("tests/fixtures/bad_syntax.cpp", "examples/sum_brute.cpp")
        self.assertEqual(code, 2)
        self.assertIn("failed to compile", out)


if __name__ == "__main__":
    unittest.main()
