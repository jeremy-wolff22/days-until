"""Tests of check.py, the file that runs this project's checks.

These are not rows of REQUIREMENTS.md. They check the checker: a failed
step, a failed test, a skipped test or no tests at all must never end in
"All passed".
"""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import check

PASSES = "    def test_passes(self):\n        self.assertEqual(1, 1)\n"
FAILS = "    def test_fails(self):\n        self.assertEqual(1, 2)\n"
SKIPPED = (
    "    @unittest.skip('on purpose')\n    def test_skipped(self):\n        pass\n"
)
EXPECTED_TO_FAIL = (
    "    @unittest.expectedFailure\n"
    "    def test_expected_to_fail(self):\n"
    "        self.assertEqual(1, 2)\n"
)


def run_sample(name: str, body: str) -> tuple[bool, str]:
    """Run check.run_tests on a throwaway folder holding one small test file."""
    module = f"test_sample_{name}"
    with tempfile.TemporaryDirectory() as folder:
        source = f"import unittest\n\n\nclass Sample(unittest.TestCase):\n{body}"
        Path(folder, f"{module}.py").write_text(source)
        try:
            return check.run_tests(Path(folder), stream=io.StringIO())
        finally:
            # Leave no trace of the sample in this test run.
            sys.modules.pop(module, None)
            if folder in sys.path:
                sys.path.remove(folder)


class TestRunTests(unittest.TestCase):
    def test_all_tests_passing_is_a_pass(self) -> None:
        ok, counts = run_sample("passing", PASSES)
        self.assertTrue(ok)
        self.assertEqual(counts, "Tests: 1 run, 1 passed, 0 failed, 0 skipped.")

    def test_a_failed_test_is_not_a_pass(self) -> None:
        ok, counts = run_sample("failing", PASSES + "\n" + FAILS)
        self.assertFalse(ok)
        self.assertIn("2 run, 1 passed, 1 failed, 0 skipped.", counts)

    def test_a_skipped_test_is_not_a_pass(self) -> None:
        ok, counts = run_sample("skipping", PASSES + "\n" + SKIPPED)
        self.assertFalse(ok)
        self.assertIn("2 run, 1 passed, 0 failed, 1 skipped.", counts)
        self.assertIn("not complete", counts)

    def test_a_test_marked_expected_to_fail_is_not_a_pass(self) -> None:
        ok, counts = run_sample("expecting", PASSES + "\n" + EXPECTED_TO_FAIL)
        self.assertFalse(ok)
        self.assertIn('1 marked "expected to fail"', counts)

    def test_no_tests_at_all_is_not_a_pass(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            ok, counts = check.run_tests(Path(folder), stream=io.StringIO())
        self.assertFalse(ok)
        self.assertIn("0 run", counts)


class TestRunSteps(unittest.TestCase):
    def run_steps_quietly(self, steps: list[tuple[str, list[str]]]) -> list[str]:
        with redirect_stdout(io.StringIO()):
            return check.run_steps(steps)

    def test_a_failed_step_is_reported_and_later_steps_still_run(self) -> None:
        steps = [
            ("Breaks", [sys.executable, "-c", "raise SystemExit(1)"]),
            ("Works", [sys.executable, "-c", "pass"]),
            ("Breaks too", [sys.executable, "-c", "raise SystemExit(3)"]),
        ]
        self.assertEqual(self.run_steps_quietly(steps), ["Breaks", "Breaks too"])

    def test_steps_that_work_are_not_reported(self) -> None:
        steps = [("Works", [sys.executable, "-c", "pass"])]
        self.assertEqual(self.run_steps_quietly(steps), [])


class TestMain(unittest.TestCase):
    def run_main(
        self, args: list[str], failed_steps: list[str], tests_ok: bool
    ) -> tuple[int, str]:
        """Run check.main with the real steps and tests swapped for fixed answers."""
        out = io.StringIO()
        with (
            mock.patch.object(check, "run_steps", return_value=list(failed_steps)),
            mock.patch.object(check, "run_tests", return_value=(tests_ok, "COUNTS")),
            redirect_stdout(out),
        ):
            code = check.main(args)
        return code, out.getvalue()

    def test_wrong_use_gives_exit_code_2(self) -> None:
        for args in ([], ["nonsense"], ["fast", "full"]):
            with self.subTest(args=args):
                code, _ = self.run_main(args, [], True)
                self.assertEqual(code, 2)

    def test_everything_passing_gives_exit_code_0(self) -> None:
        code, output = self.run_main(["full"], [], True)
        self.assertEqual(code, 0)
        self.assertIn("COUNTS\nAll passed.", output)

    def test_tests_not_passing_gives_exit_code_1(self) -> None:
        code, output = self.run_main(["full"], [], False)
        self.assertEqual(code, 1)
        self.assertIn("COUNTS\nFAILED: Tests", output)
        self.assertNotIn("All passed", output)

    def test_a_failed_step_gives_exit_code_1(self) -> None:
        for mode in ("fast", "full"):
            with self.subTest(mode=mode):
                code, output = self.run_main([mode], ["Linter"], True)
                self.assertEqual(code, 1)
                self.assertIn("FAILED: Linter", output)
                self.assertNotIn("All passed", output)

    def test_the_fast_check_does_not_run_the_tests(self) -> None:
        with (
            mock.patch.object(check, "run_steps", return_value=[]),
            mock.patch.object(check, "run_tests") as run_tests,
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(check.main(["fast"]), 0)
        run_tests.assert_not_called()


if __name__ == "__main__":
    unittest.main()
