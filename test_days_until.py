"""One test for each row of the Tests table in REQUIREMENTS.md."""

import io
import os
import time
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timezone
from unittest import mock

from days_until import BAD_INPUT, main

TODAY = date(2026, 12, 16)


def run(args, today=TODAY):
    """Run the program. Return what it printed and its exit code."""
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(args, today=today)
    return out.getvalue().strip(), code


class TestDaysUntil(unittest.TestCase):
    def test_1_1_future_date(self):
        self.assertEqual(run(["2026-12-25"]), ("9 days until 2026-12-25.", 0))

    def test_1_2_one_day_left(self):
        self.assertEqual(run(["2026-12-17"]), ("1 day until 2026-12-17.", 0))

    def test_2_1_today(self):
        self.assertEqual(run(["2026-12-16"]), ("2026-12-16 is today.", 0))

    def test_3_1_past_date(self):
        self.assertEqual(run(["2026-12-10"]), ("2026-12-10 was 6 days ago.", 0))

    def test_3_2_one_day_ago(self):
        self.assertEqual(run(["2026-12-15"]), ("2026-12-15 was 1 day ago.", 0))

    def test_4_1_counts_across_a_leap_day(self):
        output, _ = run(["2028-03-01"], today=date(2028, 2, 28))
        self.assertEqual(output, "2 days until 2028-03-01.")

    def test_4_2_real_february_29(self):
        output, _ = run(["2028-02-29"])
        self.assertEqual(output, "440 days until 2028-02-29.")

    def test_4_3_year_2000_february_29(self):
        output, _ = run(["2000-02-29"])
        self.assertEqual(output, "2000-02-29 was 9787 days ago.")

    def test_5_1_words_instead_of_a_date(self):
        self.assertEqual(run(["next tuesday"]), (BAD_INPUT, 1))

    def test_5_2_february_30(self):
        self.assertEqual(run(["2026-02-30"]), (BAD_INPUT, 1))

    def test_5_3_february_29_in_2027(self):
        self.assertEqual(run(["2027-02-29"]), (BAD_INPUT, 1))

    def test_5_4_february_29_in_2100(self):
        self.assertEqual(run(["2100-02-29"]), (BAD_INPUT, 1))

    def test_5_5_no_dashes(self):
        self.assertEqual(run(["20261225"]), (BAD_INPUT, 1))

    def test_5_6_short_month_and_day(self):
        self.assertEqual(run(["2026-1-5"]), (BAD_INPUT, 1))

    def test_5_7_no_date(self):
        self.assertEqual(run([]), (BAD_INPUT, 1))

    def test_5_8_two_dates(self):
        self.assertEqual(run(["2026-12-25", "2026-12-26"]), (BAD_INPUT, 1))

    def test_6_1_spaces_around_the_date(self):
        output, _ = run([" 2026-12-25 "])
        self.assertEqual(output, "9 days until 2026-12-25.")

    @unittest.skipUnless(hasattr(time, "tzset"), "needs a settable time zone")
    def test_7_1_today_is_the_computers_own_date(self):
        # The computer is 5 hours behind UTC. Its clock says 23:30 on
        # 2026-12-16. In UTC it is already 04:30 on 2026-12-17.
        moment = datetime(2026, 12, 17, 4, 30, tzinfo=timezone.utc).timestamp()
        old_zone = os.environ.get("TZ")
        os.environ["TZ"] = "EST5"
        time.tzset()
        try:
            with mock.patch("time.time", return_value=moment):
                output, _ = run(["2026-12-25"], today=None)
        finally:
            if old_zone is None:
                del os.environ["TZ"]
            else:
                os.environ["TZ"] = old_zone
            time.tzset()
        self.assertEqual(output, "9 days until 2026-12-25.")


if __name__ == "__main__":
    unittest.main()
