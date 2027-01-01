"""Run this project's checks.

    python check.py fast    the linter and the type check
    python check.py full    those, and all the tests

The tools must be installed first:

    python -m pip install -r requirements-dev.txt
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each step has a plain name and the command that runs it.
FAST = [
    ("Linter", [sys.executable, "-m", "ruff", "check", "."]),
    ("Code layout", [sys.executable, "-m", "ruff", "format", "--check", "."]),
    ("Type check", [sys.executable, "-m", "mypy"]),
]
TESTS = [
    ("Tests", [sys.executable, "-m", "unittest", "-v"]),
]
MODES = {"fast": FAST, "full": FAST + TESTS}


def run_steps(steps: list[tuple[str, list[str]]]) -> list[str]:
    """Run every step, even after one fails. Return the names that failed."""
    failed = []
    for name, command in steps:
        print(f"\n=== {name} ===", flush=True)
        if subprocess.run(command, cwd=HERE).returncode != 0:
            failed.append(name)
    return failed


def main(args: list[str]) -> int:
    """Run the checks. Return 0 if all passed, 1 if any failed, 2 if misused."""
    if len(args) != 1 or args[0] not in MODES:
        print(__doc__)
        return 2
    mode = args[0]
    failed = run_steps(MODES[mode])
    print(f"\n=== Result of the {mode} check ===")
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("All passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
