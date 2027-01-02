"""Tests for rows 5.15, 5.16, 6.2, 7.2 and 8.1 to 10.11 of the Tests table.

One test for each row of the table in REQUIREMENTS.md. Each test's name
starts with its row's number.

Except for the three that start the program as a real command (8.6, 9.9
and 9.10), every test here compares normal output exactly and checks that
error output is empty.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, date, datetime
from pathlib import Path
from unittest import mock

from days_until import main

FOLDER = Path(__file__).resolve().parent

# Requirement 5's message, written out here on purpose, so that these
# tests notice if the program's wording changes.
THE_MESSAGE = "Please type a real date like 2026-12-25."

TODAY = date(2026, 12, 16)

# What bad input must give: the message on normal output, nothing on
# error output, and exit code 1.
BAD = (THE_MESSAGE + "\n", "", 1)


def call_main(args: list[str], today: date | None = TODAY) -> tuple[str, str, int]:
    """Call the program's main function.

    Return exactly what it printed on normal output, exactly what it
    printed on error output, and its exit code.
    """
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(args, today=today)
    return out.getvalue(), err.getvalue(), code


def good(line: str) -> tuple[str, str, int]:
    """What a good answer must give: the line and one line break on normal
    output, nothing on error output, and exit code 0."""
    return (line + "\n", "", 0)


def type_command(*words: str, output_as: str | None = None) -> tuple[str, int]:
    """Run the program the way a person types it: python days_until.py ...

    Return normal output and error output together, and the exit code.
    "output_as" sets PYTHONIOENCODING, which tells Python which characters
    the output can show.
    """
    settings = dict(os.environ)
    if output_as is not None:
        settings["PYTHONIOENCODING"] = output_as
    done = subprocess.run(
        [sys.executable, "days_until.py", *words],
        cwd=FOLDER,
        env=settings,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    # Normal Python text reading would turn other line endings into "\n".
    # Decoding the raw bytes keeps exactly what the program sent.
    return done.stdout.decode(output_as or "utf-8"), done.returncode


def right_answers(shown_name: str, before: date, after: date) -> list[str]:
    """The right answers for "9999-12-31 <name>" typed as a real command.

    If midnight passes while the test runs, either day's answer is right.
    """
    far = date(9999, 12, 31)
    return [
        f"{(far - today).days} days until {shown_name} (9999-12-31).\n"
        for today in (before, after)
    ]


class TestBadDatesAndBlanks(unittest.TestCase):
    def test_5_15_a_week_date(self) -> None:
        self.assertEqual(call_main(["2026-W52-5"]), BAD)

    def test_5_16_year_0000(self) -> None:
        self.assertEqual(call_main(["0000-01-01"]), BAD)

    def test_6_2_a_tab_before_and_a_line_break_after_the_date(self) -> None:
        shown = call_main(["\t2026-12-25\n"])
        self.assertEqual(shown, good("9 days until 2026-12-25."))


class TestToday(unittest.TestCase):
    @unittest.skipUnless(hasattr(time, "tzset"), "needs a settable time zone")
    def test_7_2_today_is_the_computers_own_date_ahead_of_utc(self) -> None:
        # The computer is on Tokyo time, 9 hours ahead of UTC. Its clock
        # says 00:30 on 2026-12-17. In UTC it is still 15:30 on 2026-12-16.
        moment = datetime(2026, 12, 16, 15, 30, tzinfo=UTC).timestamp()
        old_zone = os.environ.get("TZ")
        os.environ["TZ"] = "JST-9"
        time.tzset()
        try:
            with mock.patch("time.time", return_value=moment):
                shown = call_main(["2026-12-25"], today=None)
        finally:
            if old_zone is None:
                del os.environ["TZ"]
            else:
                os.environ["TZ"] = old_zone
            time.tzset()
        self.assertEqual(shown, good("8 days until 2026-12-25."))


class TestTheAnswerSaysTheName(unittest.TestCase):
    def test_8_1_future_date_with_a_name(self) -> None:
        shown = call_main(["2026-12-25", "Christmas"])
        self.assertEqual(shown, good("9 days until Christmas (2026-12-25)."))

    def test_8_2_one_day_left_with_a_name(self) -> None:
        shown = call_main(["2026-12-17", "Payday"])
        self.assertEqual(shown, good("1 day until Payday (2026-12-17)."))

    def test_8_3_today_with_a_name(self) -> None:
        shown = call_main(["2026-12-16", "Payday"])
        self.assertEqual(shown, good("Payday (2026-12-16) is today."))

    def test_8_4_past_date_with_a_name(self) -> None:
        shown = call_main(["2026-12-10", "Payday"])
        self.assertEqual(shown, good("Payday (2026-12-10) was 6 days ago."))

    def test_8_5_one_day_ago_with_a_name(self) -> None:
        shown = call_main(["2026-12-15", "Payday"])
        self.assertEqual(shown, good("Payday (2026-12-15) was 1 day ago."))

    def test_8_6_typed_command_with_a_name(self) -> None:
        before = date.today()
        shown, code = type_command("9999-12-31", "Christmas")
        after = date.today()
        self.assertIn(shown, right_answers("Christmas", before, after))
        self.assertEqual(code, 0)


class TestWhatTheNameIs(unittest.TestCase):
    def test_9_1_two_words_without_quotes(self) -> None:
        shown = call_main(["2027-01-01", "New", "Year"])
        self.assertEqual(shown, good("16 days until New Year (2027-01-01)."))

    def test_9_2_spaces_around_and_inside_a_quoted_name(self) -> None:
        shown = call_main(["2027-01-01", "  New   Year  "])
        self.assertEqual(shown, good("16 days until New Year (2027-01-01)."))

    def test_9_3_an_empty_name(self) -> None:
        shown = call_main(["2026-12-25", ""])
        self.assertEqual(shown, good("9 days until 2026-12-25."))

    def test_9_4_a_name_of_three_spaces(self) -> None:
        shown = call_main(["2026-12-25", "   "])
        self.assertEqual(shown, good("9 days until 2026-12-25."))

    def test_9_5_capital_letters_and_punctuation_stay(self) -> None:
        shown = call_main(["2026-12-24", "christmas", "EVE!"])
        self.assertEqual(shown, good("8 days until christmas EVE! (2026-12-24)."))

    def test_9_6_a_name_that_starts_with_a_dash(self) -> None:
        shown = call_main(["2026-12-25", "-party"])
        self.assertEqual(shown, good("9 days until -party (2026-12-25)."))

    def test_9_7_tabs_and_line_breaks_in_a_name(self) -> None:
        shown = call_main(["2027-01-01", "\tNew\tYear\nParty\n"])
        self.assertEqual(shown, good("16 days until New Year Party (2027-01-01)."))

    def test_9_8_a_longer_name_with_a_date_inside_it(self) -> None:
        shown = call_main(["2026-12-25", "Trip", "2027-01-05"])
        self.assertEqual(shown, good("9 days until Trip 2027-01-05 (2026-12-25)."))

    def test_9_9_typed_command_with_an_accent_the_output_can_show(self) -> None:
        before = date.today()
        shown, code = type_command("9999-12-31", "No\u00ebl", output_as="utf-8")
        after = date.today()
        self.assertIn(shown, right_answers("No\u00ebl", before, after))
        self.assertEqual(code, 0)

    def test_9_10_typed_command_with_an_accent_the_output_cannot_show(self) -> None:
        before = date.today()
        shown, code = type_command("9999-12-31", "No\u00ebl", output_as="ascii")
        after = date.today()
        self.assertIn(shown, right_answers("No?l", before, after))
        self.assertEqual(code, 0)


class TestANameDoesNotChangeTheDateRules(unittest.TestCase):
    def test_10_1_a_bad_date_with_a_name(self) -> None:
        self.assertEqual(call_main(["2026-02-30", "Party"]), BAD)

    def test_10_2_the_name_comes_first(self) -> None:
        self.assertEqual(call_main(["Christmas", "2026-12-25"]), BAD)

    def test_10_3_date_and_name_inside_one_pair_of_quotes(self) -> None:
        self.assertEqual(call_main(["2026-12-25 Christmas"]), BAD)

    def test_10_4_a_name_in_the_date_form_that_is_not_a_real_date(self) -> None:
        self.assertEqual(call_main(["2026-12-25", "2026-02-30"]), BAD)

    def test_10_5_a_second_date_with_spaces_around_it(self) -> None:
        self.assertEqual(call_main(["2026-12-25", " 2026-12-26 "]), BAD)

    def test_10_6_three_dates(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26", "2026-12-27"])
        self.assertEqual(shown, BAD)

    def test_10_7_the_second_and_third_date_inside_one_pair_of_quotes(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26 2026-12-27"])
        self.assertEqual(shown, BAD)

    def test_10_8_four_dates_and_one_is_not_a_real_date(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26", "2026-02-30", "2026-12-28"])
        self.assertEqual(shown, BAD)

    def test_10_9_dates_and_one_other_word(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26", "2026-12-27", "Trip"])
        self.assertEqual(
            shown, good("9 days until 2026-12-26 2026-12-27 Trip (2026-12-25).")
        )

    def test_10_10_a_name_that_only_starts_like_a_date(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26th"])
        self.assertEqual(shown, good("9 days until 2026-12-26th (2026-12-25)."))

    def test_10_11_a_word_that_is_not_a_date_between_two_dates(self) -> None:
        shown = call_main(["2026-12-25", "2026-12-26", "and", "2026-12-27"])
        self.assertEqual(
            shown, good("9 days until 2026-12-26 and 2026-12-27 (2026-12-25).")
        )


if __name__ == "__main__":
    unittest.main()
