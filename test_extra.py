"""Extra tests. They have no row in the Tests table of REQUIREMENTS.md yet.

test_days_until.py has one test for each row of that table. The tests here
were added after the first independent review, which found gaps those rows
leave open. Each test says which requirement it supports.
"""

from __future__ import annotations

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

from days_until import main

FOLDER = Path(__file__).resolve().parent

# Requirement 5's message, written out here on purpose. The other tests
# borrow it from the program, so they cannot notice if its wording changes.
THE_MESSAGE = "Please type a real date like 2026-12-25."

TODAY = date(2026, 12, 16)


def type_command(*words: str) -> tuple[str, int]:
    """Run the program the way a person types it: python days_until.py ...

    Return everything it showed on the screen, and its exit code.
    """
    done = subprocess.run(
        [sys.executable, "days_until.py", *words],
        cwd=FOLDER,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return done.stdout, done.returncode


def call_main(args: list[str]) -> tuple[str, int]:
    """Call the program's main function. Return exactly what it printed,
    and its exit code."""
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(args, today=TODAY)
    return out.getvalue(), code


class TestTheTypedCommand(unittest.TestCase):
    """The program, started as a real command. "Today" is the computer's
    real date here, so the good date is far in the future and the test
    works out the number of days itself."""

    def test_typed_command_with_a_good_date(self) -> None:
        # Supports requirements 1 and 6.
        far = date(9999, 12, 31)
        before = date.today()
        shown, code = type_command("9999-12-31")
        after = date.today()
        # If midnight passes while the test runs, either day's answer is right.
        right_answers = [
            f"{(far - today).days} days until 9999-12-31.\n"
            for today in (before, after)
        ]
        self.assertIn(shown, right_answers)
        self.assertEqual(code, 0)

    def test_typed_command_with_bad_input(self) -> None:
        # Supports requirement 5.
        self.assertEqual(type_command("banana"), (THE_MESSAGE + "\n", 1))

    def test_typed_command_with_no_date(self) -> None:
        # Supports requirements 5 and 6.
        self.assertEqual(type_command(), (THE_MESSAGE + "\n", 1))

    def test_typed_command_with_two_dates(self) -> None:
        # Supports requirements 5 and 6: exactly one date is typed.
        shown = type_command("2026-12-25", "2026-12-26")
        self.assertEqual(shown, (THE_MESSAGE + "\n", 1))


class TestExtraCases(unittest.TestCase):
    def test_exact_wording_of_the_message(self) -> None:
        # Supports requirement 5.
        requirements = (FOLDER / "REQUIREMENTS.md").read_text(encoding="utf-8")
        self.assertIn(f'"{THE_MESSAGE}"', requirements)
        self.assertEqual(call_main(["banana"]), (THE_MESSAGE + "\n", 1))

    def test_extra_characters_after_the_date(self) -> None:
        # Supports requirement 6: only the YYYY-MM-DD form is accepted.
        self.assertEqual(call_main(["2026-12-012"]), (THE_MESSAGE + "\n", 1))

    def test_digits_that_are_not_0_to_9(self) -> None:
        # Supports requirement 6. This is 2026-12-25 in Arabic-Indic digits.
        typed = "\u0662\u0660\u0662\u0666-\u0661\u0662-\u0662\u0665"
        self.assertEqual(call_main([typed]), (THE_MESSAGE + "\n", 1))


if __name__ == "__main__":
    unittest.main()
