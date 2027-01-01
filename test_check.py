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
from collections.abc import Callable, Mapping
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


# The marks are put together from pieces here, so that this file does not
# hold one itself: the search also reads this file.
HASH = "#"
DECORATOR = "no_type_" + "check"
LOOK_AWAY_MARKS = [
    f"x = 1  {HASH} noqa",
    f"x = 1  {HASH}noqa: E501",
    f"{HASH} ruff: noqa",
    f"{HASH} ruff: ignore[F401]",
    f"{HASH} ruff: disable[F401]",
    f"{HASH} ruff: file-ignore[F401]",
    f"{HASH} flake8: noqa",
    f"{HASH} isort: off",
    f"{HASH} isort: skip_file",
    f"{HASH} yapf: disable",
    f"x = 1  {HASH} type: ignore",
    f"x = 1  {HASH} type: ignore[arg-type]",
    f"x = 1  {HASH}  TYPE:ignore",
    f"{HASH} mypy: ignore-errors",
    f'{HASH} mypy: disable-error-code="assignment"',
    f"{HASH} mypy: allow-untyped-defs",
    f"{HASH} mypy: strict-equality, ignore-errors",
    f"x = 1  {HASH} pyright: ignore",
    f"{HASH} fmt: off",
    f"x = [1,2]  {HASH} fmt: skip",
    f"@{DECORATOR}",
    f"from typing import {DECORATOR}",
]
MAY_FAIL_UNSEEN = [
    "        continue-on-error: true",
    "        continue-on-error: True",
    "        continue-on-error: ${{ true }}",
    '        "continue-on-error": true',
    "        continue-on-error: false  # or is it",
    "      - run: python check.py full || true",
    "      - run: python check.py full || :",
    "      - run: python check.py full || exit 0",
    "      - run: python check.py full||echo failed",
    "        if: false",
    "      - if: ${{ false }}",
    "        \"if\": github.event_name == 'never'",
    "    IF: false",
    "        shell: bash -c 'exit 0'",
    "defaults:",
    "        working-directory: docs",
]
HARMLESS_PYTHON = [
    "x = 1  # a plain comment about types and formats",
    "ignore = 'noqa'",
    "continue_on_error = True",
    "y = x if x else 2  # if: this is not a workflow file",
    "z = x or y",
]
HARMLESS_WORKFLOW = [
    "name: checks",
    "on: [push, pull_request]",
    "jobs:",
    "  full-check:",
    "    name: Full check",
    "    steps:",
    "      - uses: actions/checkout@v7",
    f"      - name: See if it works  {HASH} noqa",
    "        continue-on-error: false",
    "      - run: python check.py full",
]
THE_STEP = "      - run: python check.py full\n"


def search_with(
    search: Callable[[Path], list[str]], files: Mapping[str, str | bytes]
) -> list[str]:
    """Write the files into a throwaway folder and run a search on it."""
    with tempfile.TemporaryDirectory() as folder:
        for name, content in files.items():
            path = Path(folder, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
        return search(Path(folder))


class TestSwitchedOffChecks(unittest.TestCase):
    def search(self, files: Mapping[str, str | bytes]) -> list[str]:
        return search_with(check.find_switched_off_checks, files)

    def test_a_clean_project_has_none(self) -> None:
        files = {
            "program.py": "\n".join(HARMLESS_PYTHON) + "\n",
            ".github/workflows/tests.yml": "\n".join(HARMLESS_WORKFLOW) + "\n",
        }
        self.assertEqual(self.search(files), [])

    def test_each_mark_that_makes_a_tool_look_away_is_found(self) -> None:
        for mark in LOOK_AWAY_MARKS:
            for name in ("program.py", "notes_on_types.pyi", "notebook.ipynb"):
                with self.subTest(mark=mark, name=name):
                    found = self.search({name: f"y = 2\n{mark}\n"})
                    self.assertEqual(
                        found, [f"{name}, line 2: a mark that makes a tool look away"]
                    )

    def test_each_step_that_may_fail_or_be_skipped_unseen_is_found(self) -> None:
        for line in MAY_FAIL_UNSEEN:
            for name in (".github/workflows/tests.yml", ".github/workflows/x.yaml"):
                with self.subTest(line=line, name=name):
                    found = self.search({name: f"jobs:\n  a:\n{line}\n"})
                    self.assertEqual(
                        found,
                        [f"{name}, line 3: a line that can hide a failed step"],
                    )

    def test_files_in_folders_are_searched_too(self) -> None:
        names = (
            "tools/helper.py",
            ".claude/hooks/helper.py",
            "a/b/c/d.py",
            "tools/venv/deep.py",
        )
        for name in names:
            with self.subTest(name=name):
                found = self.search({name: LOOK_AWAY_MARKS[0] + "\n"})
                self.assertEqual(
                    found, [f"{name}, line 1: a mark that makes a tool look away"]
                )

    def test_folders_that_are_not_ours_are_left_out(self) -> None:
        marked = LOOK_AWAY_MARKS[0] + "\n"
        files = {f"{folder}/lib/tool.py": marked for folder in check.NOT_OURS}
        self.assertEqual(len(files), 6)
        self.assertEqual(self.search(files), [])

    def test_a_broken_link_is_passed_over(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "program.py").write_text(LOOK_AWAY_MARKS[0] + "\n")
            Path(folder, ".#program.py").symlink_to("points-to-nothing")
            found = check.find_switched_off_checks(Path(folder))
        self.assertEqual(
            found, ["program.py, line 1: a mark that makes a tool look away"]
        )

    def test_other_kinds_of_files_are_left_out(self) -> None:
        files = {
            "README.md": LOOK_AWAY_MARKS[0] + "\n" + MAY_FAIL_UNSEEN[0] + "\n",
            "program.py": MAY_FAIL_UNSEEN[0].strip() + "\n",
            "notes.yml": MAY_FAIL_UNSEEN[0] + "\n",
            ".github/workflows/readme.txt": MAY_FAIL_UNSEEN[0] + "\n",
            ".github/workflows/tests.yml": LOOK_AWAY_MARKS[0] + "\n",
        }
        self.assertEqual(self.search(files), [])

    def test_every_mark_in_a_file_is_reported_with_its_own_line(self) -> None:
        text = f"a = 1\n{LOOK_AWAY_MARKS[0]}\nb = 2\n{LOOK_AWAY_MARKS[10]}\n"
        self.assertEqual(
            self.search({"program.py": text}),
            [
                "program.py, line 2: a mark that makes a tool look away",
                "program.py, line 4: a mark that makes a tool look away",
            ],
        )

    def test_a_file_that_is_not_proper_text_is_still_searched(self) -> None:
        broken = b"a = '\xff\xfe'\n" + LOOK_AWAY_MARKS[0].encode() + b"\n"
        self.assertEqual(
            self.search({"program.py": broken}),
            ["program.py, line 2: a mark that makes a tool look away"],
        )


class TestMissingFullCheck(unittest.TestCase):
    def search(self, files: Mapping[str, str | bytes]) -> list[str]:
        return search_with(check.find_missing_full_check, files)

    def test_the_plain_step_is_enough(self) -> None:
        for name in (".github/workflows/tests.yml", ".github/workflows/x.yaml"):
            with self.subTest(name=name):
                self.assertEqual(self.search({name: "jobs:\n" + THE_STEP}), [])

    def test_a_step_with_something_added_does_not_count(self) -> None:
        for extra in ("; true", " | tee log.txt", " || true", " && true", " -v"):
            with self.subTest(extra=extra):
                step = THE_STEP.rstrip("\n") + extra + "\n"
                found = self.search({".github/workflows/tests.yml": step})
                self.assertEqual(len(found), 1)
                self.assertIn("python check.py full", found[0])

    def test_what_comes_after_the_step_at_the_same_level_is_fine(self) -> None:
        for after in ("", "\n\n", "      - run: echo done\n", "\n  other-job:\n"):
            with self.subTest(after=after):
                text = "jobs:\n" + THE_STEP + after
                self.assertEqual(self.search({".github/workflows/tests.yml": text}), [])

    def test_a_step_with_something_added_under_it_does_not_count(self) -> None:
        for under in (
            "        | cat\n",
            "\n        | cat\n",
            "        shell: bash -c 'exit 0'\n",
            "        env:\n          A: b\n",
            "       # a comment\n",
        ):
            with self.subTest(under=under):
                text = "jobs:\n" + THE_STEP + under
                found = self.search({".github/workflows/tests.yml": text})
                self.assertEqual(len(found), 1)
                self.assertIn("nothing added under it", found[0])

    def test_another_command_does_not_count(self) -> None:
        for step in ("      - run: python check.py fast\n", "      - run: true\n", ""):
            with self.subTest(step=step):
                found = self.search({".github/workflows/tests.yml": step})
                self.assertEqual(len(found), 1)

    def test_the_step_in_another_place_does_not_count(self) -> None:
        files = {
            "tests.yml": THE_STEP,
            ".github/tests.yml": THE_STEP,
            ".github/workflows/notes.txt": THE_STEP,
            "program.py": 'x = """\n' + THE_STEP + '"""\n',
        }
        self.assertEqual(len(self.search(files)), 1)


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
            mock.patch.object(check, "find_missing_full_check", return_value=[]),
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

    def test_a_missing_full_check_step_gives_exit_code_1(self) -> None:
        out = io.StringIO()
        with (
            mock.patch.object(check, "run_steps", return_value=[]),
            mock.patch.object(check, "find_switched_off_checks", return_value=[]),
            mock.patch.object(
                check, "find_missing_full_check", return_value=["NO STEP"]
            ),
            redirect_stdout(out),
        ):
            code = check.main(["fast"])
        self.assertEqual(code, 1)
        self.assertIn("NO STEP", out.getvalue())
        self.assertIn("FAILED: Switched-off checks", out.getvalue())

    def test_both_searches_are_made_in_this_project(self) -> None:
        with (
            mock.patch.object(check, "run_steps", return_value=[]),
            mock.patch.object(
                check, "find_switched_off_checks", return_value=[]
            ) as marks,
            mock.patch.object(
                check, "find_missing_full_check", return_value=[]
            ) as step,
            redirect_stdout(io.StringIO()),
        ):
            check.main(["fast"])
        marks.assert_called_once_with(check.HERE)
        step.assert_called_once_with(check.HERE)

    def test_the_fast_check_does_not_run_the_tests(self) -> None:
        with (
            mock.patch.object(check, "run_steps", return_value=[]),
            mock.patch.object(check, "run_tests") as run_tests,
            mock.patch.object(check, "find_switched_off_checks", return_value=[]),
            mock.patch.object(check, "find_missing_full_check", return_value=[]),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(check.main(["fast"]), 0)
        run_tests.assert_not_called()


if __name__ == "__main__":
    unittest.main()
