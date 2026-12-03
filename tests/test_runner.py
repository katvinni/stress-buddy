import unittest
from stressbuddy.runner import compile_cpp, run_binary


class TestRunner(unittest.TestCase):
    def test_hello_works(self):
        c = compile_cpp("examples/hello.cpp")
        self.assertTrue(c.ok, c.error)
        r = run_binary(c.binary, "3 4\n")
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.stdout.strip(), "7")

    def test_compile_error_is_reported(self):
        c = compile_cpp("tests/fixtures/bad_syntax.cpp")
        self.assertFalse(c.ok)
        self.assertNotEqual(c.error, "")

    def test_timeout_is_caught(self):
        c = compile_cpp("tests/fixtures/loop.cpp")
        self.assertTrue(c.ok, c.error)
        r = run_binary(c.binary, "", timeout=1.0)
        self.assertEqual(r.status, "timeout")

    def test_crash_is_caught(self):
        c = compile_cpp("tests/fixtures/crash.cpp")
        self.assertTrue(c.ok, c.error)
        r = run_binary(c.binary, "")
        self.assertEqual(r.status, "runtime_error")
        self.assertLess(r.returncode, 0)  # negative = killed by a signal


if __name__ == "__main__":
    unittest.main()
