# Requirements: Days Until

A tiny Python program. You type a date after the program's name. It tells you how many days until that date.
Standard library only.

How to run it: python days_until.py 2026-12-25

Dates are typed like this: YYYY-MM-DD (for example 2026-12-25). Only this form is accepted: 4 digits, a dash, 2 digits, a dash, 2 digits. Spaces before and after the date are ignored.

Each test sets its own "today", so the tests give the same answer every day. Unless a test says otherwise, today is 2026-12-16.

Words used here:
- Exit code: a number the program gives back when it ends. It tells other programs whether it worked: 0 means it worked, 1 means it failed.
- UTC: world time, the clock at Greenwich, England. In New York in winter it is 5 hours ahead.

## Requirements

| # | Requirement |
|---|-------------|
| 1 | For a future date, it says how many days are left. It says "1 day" for one day and "days" for any other number. It exits with code 0. |
| 2 | For today's date, it says the day is today. It exits with code 0. |
| 3 | For a past date, it says how many days ago it was. It says "1 day" for one day and "days" for any other number. It exits with code 0. |
| 4 | It counts leap days correctly, and it knows which February 29s are real. |
| 5 | For bad input, it shows this message and does not crash: "Please type a real date like 2026-12-25." It exits with code 1. |
| 6 | You type exactly one date after the program's name. Spaces before and after it are ignored. Only the YYYY-MM-DD form is accepted. |
| 7 | "Today" is the computer's own date, in its own time zone, when the program runs. |

## Tests

Each test has one input and its own number. "The message" means requirement 5's message. The exit code is checked where the table gives one.

| Test | Proves | Today | Input | Expected output | Exit code |
|------|--------|-------|-------|-----------------|-----------|
| 1.1 | 1 | 2026-12-16 | 2026-12-25 | 9 days until 2026-12-25. | 0 |
| 1.2 | 1 | 2026-12-16 | 2026-12-17 | 1 day until 2026-12-17. | 0 |
| 2.1 | 2 | 2026-12-16 | 2026-12-16 | 2026-12-16 is today. | 0 |
| 3.1 | 3 | 2026-12-16 | 2026-12-10 | 2026-12-10 was 6 days ago. | 0 |
| 3.2 | 3 | 2026-12-16 | 2026-12-15 | 2026-12-15 was 1 day ago. | 0 |
| 4.1 | 4 | 2028-02-28 | 2028-03-01 | 2 days until 2028-03-01. (2028 has a February 29.) | |
| 4.2 | 4 | 2026-12-16 | 2028-02-29 | 440 days until 2028-02-29. | |
| 4.3 | 4 | 2026-12-16 | 2000-02-29 | 2000-02-29 was 9787 days ago. (2000 can be divided by 400, so it is a leap year.) | |
| 5.1 | 5 | 2026-12-16 | next tuesday | The message | 1 |
| 5.2 | 5 | 2026-12-16 | 2026-02-30 | The message | 1 |
| 5.3 | 4, 5 | 2026-12-16 | 2027-02-29 | The message (2027 is not a leap year) | 1 |
| 5.4 | 4, 5 | 2026-12-16 | 2100-02-29 | The message (2100 can be divided by 100 but not by 400, so it is not a leap year) | 1 |
| 5.5 | 5, 6 | 2026-12-16 | 20261225 | The message | 1 |
| 5.6 | 5, 6 | 2026-12-16 | 2026-1-5 | The message | 1 |
| 5.7 | 5, 6 | 2026-12-16 | (no date) | The message | 1 |
| 5.8 | 5, 6 | 2026-12-16 | 2026-12-25 2026-12-26 (two dates) | The message | 1 |
| 6.1 | 6 | 2026-12-16 | " 2026-12-25 " (in quotes, with a space before and after) | 9 days until 2026-12-25. | |
| 7.1 | 7 | 2026-12-16 at 23:30 on the computer (already 2026-12-17 in UTC) | 2026-12-25 | 9 days until 2026-12-25. | |
