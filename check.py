"""Run this project's checks.

    python check.py fast    the linter, the code layout, the type check,
                            and a search for switched-off checks
    python check.py full    those, and all the tests

The full check passes only if every test ran and passed. A skipped test,
or no tests at all, makes it fail: a check with a hole in it is not complete.

"Switched-off checks" are marks that tell a tool to look away: a comment
that makes the linter, the type check or the layout check skip a line or a
file, and a step in the GitHub file that is allowed to fail. Fix the problem
the tool reports instead.

The tools must be installed first:

    python -m pip install -r requirements-dev.txt
"""

from __future__ import annotations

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

# Comments that make a checking tool skip a line or a whole file.
LOOK_AWAY_COMMENT = re.compile(
    r"#\s*(?:(?:ruff|flake8)\s*:\s*)?noqa"
    r"|#\s*type\s*:\s*ignore"
    r"|#\s*mypy\s*:\s*ignore-errors"
    r"|#\s*pyright\s*:\s*ignore"
    r"|#\s*fmt\s*:\s*(?:off|skip)",
    re.IGNORECASE,
)
# Ways to let a step in a GitHub workflow file fail without failing the run.
ALLOWED_TO_FAIL = re.compile(
    r"continue-on-error\s*:\s*true|\|\|\s*true\b", re.IGNORECASE
)
# Folders that are not this project's own code.
NOT_OURS = ("venv", "__pycache__")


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


def project_files(folder: Path) -> list[Path]:
    """Return the project's own files: no tool folders, no hidden folders.

    The .github folder is hidden, but it is ours, so it is kept.
    """
    found = []
    for path in sorted(folder.rglob("*")):
        above = path.relative_to(folder).parts[:-1]
        hidden = any(part.startswith(".") and part != ".github" for part in above)
        if path.is_file() and not hidden and not any(p in NOT_OURS for p in above):
            found.append(path)
    return found


def find_switched_off_checks(folder: Path) -> list[str]:
    """Return one line of plain text for each switched-off check in a folder."""
    found = []
    for path in project_files(folder):
        name = path.relative_to(folder).as_posix()
        if path.suffix == ".py":
            pattern, what = LOOK_AWAY_COMMENT, "a comment that makes a tool look away"
        elif name.startswith(".github/workflows/") and path.suffix in (".yml", ".yaml"):
            pattern, what = ALLOWED_TO_FAIL, "a step that is allowed to fail"
        else:
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for number, line in enumerate(lines, start=1):
            if pattern.search(line):
                found.append(f"{name}, line {number}: {what}")
    return found


def main(args: list[str]) -> int:
    """Run the checks. Return 0 if all passed, 1 if any failed, 2 if misused."""
    if len(args) != 1 or args[0] not in MODES:
        print(__doc__)
        return 2
    mode = args[0]
    failed = run_steps(STATIC_STEPS)
    print("\n=== Switched-off checks ===", flush=True)
    switched_off = find_switched_off_checks(HERE)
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
