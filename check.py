"""Run this project's checks.

    python check.py fast    the linter, the code layout and the type check
    python check.py full    those, and all the tests

The full check passes only if every test ran and passed. A skipped test,
or no tests at all, makes it fail: a check with a hole in it is not complete.

The tools must be installed first:

    python -m pip install -r requirements-dev.txt
"""

from __future__ import annotations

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


def main(args: list[str]) -> int:
    """Run the checks. Return 0 if all passed, 1 if any failed, 2 if misused."""
    if len(args) != 1 or args[0] not in MODES:
        print(__doc__)
        return 2
    mode = args[0]
    failed = run_steps(STATIC_STEPS)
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
