"""Run this project's checks.

    python check.py fast    the linter, the code layout, the type check,
                            and a search for switched-off checks
    python check.py full    those, and all the tests

The full check passes only if every test ran and passed. A skipped test,
or no tests at all, makes it fail: a check with a hole in it is not complete.

"Switched-off checks" are marks that tell a tool to look away. Fix the
problem the tool reports instead. The search looks for:

  - in Python files, type-note files (.pyi) and notebooks (.ipynb): a mark
    that makes the linter, the type check or the layout check skip a line,
    a function or a file;
  - in the GitHub workflow files: a line that can hide a failed step;
  - and it wants one workflow step that is exactly "python check.py full",
    with nothing added under it.

The search is strict on purpose. It reads each line as plain text, so it
also stops on a harmless line that only looks like a mark, for example one
inside quotes. Reword such a line.

It is a search, not a lock. Two kinds of change get past it, and need a
reviewer's eye on the pull request:

  - Settings. It does not read settings files: a rule that is taken out of
    pyproject.toml, or a new settings file, is not found.
  - The step that runs it. The workflow file can be changed so that the full
    check step hides its own result. GitHub then shows a pass. The search
    knows some of these changes and prints FAILED in the log, but it cannot
    know them all, and it may say "None found." So always read a change to
    a workflow file, or to this file, line by line.

The tools must be installed first:

    python -m pip install -r requirements-dev.txt
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from typing import TextIO

HERE = Path(__file__).resolve().parent

# Each step has a plain name and the command that runs it.
STATIC_STEPS = [
    ("Linter", [sys.executable, "-m", "ruff", "check", "."]),
    ("Code layout", [sys.executable, "-m", "ruff", "format", "--check", "."]),
    ("Type check", [sys.executable, "-m", "mypy"]),
]
MODES = ("fast", "full")

# Marks in Python files that make a checking tool skip something: a bare
# "ignore this line" comment, any comment that gives one of the tools an
# instruction, and the decorator that switches type checking off.
LOOK_AWAY_MARK = re.compile(
    r"#\s*noqa"
    r"|#\s*type\s*:\s*ignore"
    r"|#\s*(?:ruff|flake8|isort|yapf|fmt|mypy|pyright)\s*:"
    r"|\bno_type[_]check\b",
    re.IGNORECASE,
)
# Lines in a GitHub workflow file that let a step fail, or skip it, without
# the run failing: "or else" after a command, "continue-on-error" set to
# anything but a plain false, any "if:" condition, and a line that changes
# the shell or the folder a step runs in.
MAY_FAIL_UNSEEN = re.compile(
    r"\|\|"
    r"|continue-on-error(?![\"']?\s*:\s*false\s*$)"
    r"|^\s*(?:-\s*)?[\"']?(?:if|shell|defaults|working-directory)[\"']?\s*:",
    re.IGNORECASE,
)
# The one step a workflow file must hold, with nothing added to it.
FULL_CHECK_STEP = "- run: python check.py full"
# The kinds of file that can hold a mark for the linter or the type check.
CODE_FILES = (".py", ".pyi", ".ipynb")
# Folders at the top of the project that are not this project's own files.
NOT_OURS = (".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".ruff_cache")


def run_steps(steps: list[tuple[str, list[str]]]) -> list[str]:
    """Run every step, even after one fails. Return the names that failed."""
    failed = []
    for name, command in steps:
        print(f"\n=== {name} ===", flush=True)
        if subprocess.run(command, cwd=HERE).returncode != 0:
            failed.append(name)
    return failed


def run_tests(folder: Path, stream: TextIO | None = None) -> tuple[bool, str]:
    """Run all the tests in a folder. Return (complete and passed?, the counts).

    The answer is False if a test failed, if a test was skipped or marked
    "expected to fail", or if no test ran.
    """
    suite = unittest.defaultTestLoader.discover(str(folder), top_level_dir=str(folder))
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    ran = result.testsRun
    failed = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    skipped = len(result.skipped)
    expected_to_fail = len(result.expectedFailures)
    passed = ran - failed - skipped - expected_to_fail
    counts = f"Tests: {ran} run, {passed} passed, {failed} failed, {skipped} skipped"
    if expected_to_fail:
        counts += f', {expected_to_fail} marked "expected to fail"'
    counts += "."
    if ran == 0:
        counts += " No test ran, so nothing was checked."
    elif skipped or expected_to_fail:
        counts += " Not every test really ran, so the check is not complete."
    return ran > 0 and passed == ran, counts


def project_files(folder: Path) -> list[tuple[str, list[str]]]:
    """Return (name, lines) for each of the project's own files we search.

    Those are the code files and the GitHub workflow files, in every folder
    but the ones named in NOT_OURS at the top of the project.
    """
    found = []
    for here, folders, files in os.walk(folder):
        if Path(here) == folder:
            folders[:] = [name for name in folders if name not in NOT_OURS]
        folders.sort()
        for file in sorted(files):
            path = Path(here, file)
            name = path.relative_to(folder).as_posix()
            wanted = path.suffix in CODE_FILES or is_workflow_file(name)
            if wanted and path.is_file():
                text = path.read_text(encoding="utf-8", errors="replace")
                found.append((name, text.splitlines()))
    return found


def is_workflow_file(name: str) -> bool:
    return name.startswith(".github/workflows/") and name.endswith((".yml", ".yaml"))


def find_switched_off_checks(folder: Path) -> list[str]:
    """Return one line of plain text for each switched-off check in a folder."""
    found = []
    for name, lines in project_files(folder):
        if is_workflow_file(name):
            pattern, what = MAY_FAIL_UNSEEN, "a line that can hide a failed step"
        else:
            pattern, what = LOOK_AWAY_MARK, "a mark that makes a tool look away"
        for number, line in enumerate(lines, start=1):
            if pattern.search(line):
                found.append(f"{name}, line {number}: {what}")
    return found


def indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def has_plain_full_check_step(lines: list[str]) -> bool:
    """Is the full check step there, with nothing added to it or under it?"""
    for number, line in enumerate(lines):
        if line.strip() == FULL_CHECK_STEP:
            later = [x for x in lines[number + 1 :] if x.strip()]
            if not later or indent(later[0]) <= indent(line):
                return True
    return False


def find_missing_full_check(folder: Path) -> list[str]:
    """Return one line of plain text if no workflow file runs the full check."""
    for name, lines in project_files(folder):
        if is_workflow_file(name) and has_plain_full_check_step(lines):
            return []
    return [
        f'.github/workflows: no file has the plain step "{FULL_CHECK_STEP}", '
        "with nothing added under it"
    ]


def main(args: list[str]) -> int:
    """Run the checks. Return 0 if all passed, 1 if any failed, 2 if misused."""
    if len(args) != 1 or args[0] not in MODES:
        print(__doc__)
        return 2
    mode = args[0]
    failed = run_steps(STATIC_STEPS)
    print("\n=== Switched-off checks ===", flush=True)
    switched_off = find_switched_off_checks(HERE) + find_missing_full_check(HERE)
    if switched_off:
        print("\n".join(switched_off))
        failed.append("Switched-off checks")
    else:
        print("None found.")
    counts = None
    if mode == "full":
        print("\n=== Tests ===", flush=True)
        tests_ok, counts = run_tests(HERE)
        if not tests_ok:
            failed.append("Tests")
    print(f"\n=== Result of the {mode} check ===")
    if counts:
        print(counts)
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("All passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
