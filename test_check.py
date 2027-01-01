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


# The marks are put together from two pieces here, so that this file does
# not hold one itself: the search also reads this file.
HASH = "#"
LOOK_AWAY_COMMENTS = [
    f"x = 1  {HASH} noqa",
    f"x = 1  {HASH}noqa: E501",
    f"{HASH} ruff: noqa",
    f"{HASH} flake8: noqa",
    f"x = 1  {HASH} type: ignore",
    f"x = 1  {HASH} type: ignore[arg-type]",
    f"x = 1  {HASH}  TYPE:ignore",
    f"{HASH} mypy: ignore-errors",
    f"x = 1  {HASH} pyright: ignore",
    f"{HASH} fmt: off",
    f"x = [1,2]  {HASH} fmt: skip",
]
ALLOWED_TO_FAIL = [
    "        continue-on-error: true",
    "      - run: python check.py full || true",
]
HARMLESS_LINES = [
    "x = 1  # a plain comment about types and formats",
    "ignore = 'noqa'",
    "continue_on_error = True",
]


class TestSwitchedOffChecks(unittest.TestCase):
    def search(self, files: dict[str, str]) -> list[str]:
        """Write the files into a throwaway folder and search it."""
        with tempfile.TemporaryDirectory() as folder:
            for name, text in files.items():
                path = Path(folder, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            return check.find_switched_off_checks(Path(folder))

    def test_a_clean_project_has_none(self) -> None:
        files = {
            "program.py": "\n".join(HARMLESS_LINES) + "\n",
            ".github/workflows/tests.yml": "      - run: python check.py full\n",
        }
        self.assertEqual(self.search(files), [])

    def test_each_comment_that_makes_a_tool_look_away_is_found(self) -> None:
        for comment in LOOK_AWAY_COMMENTS:
            with self.subTest(comment=comment):
                found = self.search({"program.py": f"y = 2\n{comment}\n"})
                self.assertEqual(
                    found, ["program.py, line 2: a comment that makes a tool look away"]
                )

    def test_a_step_that_is_allowed_to_fail_is_found(self) -> None:
        for line in ALLOWED_TO_FAIL:
            for name in (".github/workflows/tests.yml", ".github/workflows/x.yaml"):
                with self.subTest(line=line, name=name):
                    found = self.search({name: f"jobs:\n  a:\n{line}\n"})
                    self.assertEqual(
                        found, [f"{name}, line 3: a step that is allowed to fail"]
                    )

    def test_files_in_folders_are_searched_too(self) -> None:
        found = self.search({"tools/helper.py": LOOK_AWAY_COMMENTS[0] + "\n"})
        self.assertEqual(
            found, ["tools/helper.py, line 1: a comment that makes a tool look away"]
        )

    def test_folders_that_are_not_ours_are_left_out(self) -> None:
        marked = LOOK_AWAY_COMMENTS[0] + "\n"
        files = {
            "venv/lib/tool.py": marked,
            ".venv/lib/tool.py": marked,
            ".git/hooks/sample.py": marked,
            "__pycache__/old.py": marked,
        }
        self.assertEqual(self.search(files), [])

    def test_other_kinds_of_files_are_left_out(self) -> None:
        files = {
            "README.md": LOOK_AWAY_COMMENTS[0] + "\n" + ALLOWED_TO_FAIL[0] + "\n",
            "program.py": ALLOWED_TO_FAIL[0].strip() + "\n",
            "notes.yml": ALLOWED_TO_FAIL[0] + "\n",
        }
        self.assertEqual(self.search(files), [])

    def test_this_project_has_none(self) -> None:
        self.assertEqual(check.find_switched_off_checks(check.HERE), [])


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
        self,
        args: list[str],
        failed_steps: list[str],
        tests_ok: bool,
        switched_off: tuple[str, ...] = (),
    ) -> tuple[int, str]:
        """Run check.main with the real steps and tests swapped for fixed answers."""
        out = io.StringIO()
        with (
            mock.patch.object(check, "run_steps", return_value=list(failed_steps)),
            mock.patch.object(check, "run_tests", return_value=(tests_ok, "COUNTS")),
            mock.patch.object(
                check, "find_switched_off_checks", return_value=list(switched_off)
            ),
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

    def test_a_switched_off_check_gives_exit_code_1(self) -> None:
        for mode in ("fast", "full"):
            with self.subTest(mode=mode):
                code, output = self.run_main([mode], [], True, ("FOUND IT",))
                self.assertEqual(code, 1)
                self.assertIn("FOUND IT", output)
                self.assertIn("FAILED: Switched-off checks", output)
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
