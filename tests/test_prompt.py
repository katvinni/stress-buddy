import unittest

from stressbuddy.prompt_export import build_prompt
from stressbuddy.stress import Verdict

WA = Verdict("wrong_answer", "outputs differ", "0\n", "", "-1\n")
RE = Verdict("runtime_error", "killed by SIGSEGV", "", "boom", "3\n")


class TestPrompt(unittest.TestCase):
    def test_contains_all_parts(self):
        p = build_prompt("Find max.", "int main(){}", "1\n-1\n", WA, ["check n=1"])
        for needle in ("Find max.", "int main(){}", "-1", "Expected (brute force)",
                       "check n=1", "Level 1", "Do NOT write corrected code"):
            self.assertIn(needle, p)

    def test_missing_problem_is_stated(self):
        p = build_prompt("", "code", "1\n0\n", WA, [])
        self.assertIn("did not provide the problem statement", p)

    def test_runtime_error_includes_stderr(self):
        p = build_prompt("x", "code", "3\n0 0 0\n", RE, [])
        self.assertIn("SIGSEGV", p)
        self.assertIn("boom", p)

    def test_unshrunk_input_is_labelled(self):
        p = build_prompt("x", "code", "3\n1 2 3\n", WA, [], minimal=False)
        self.assertIn("not shrunk", p)


if __name__ == "__main__":
    unittest.main()
