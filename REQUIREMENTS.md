# Days Until: requirements

A tiny Python program. You type a date after the program's name. It tells you how many days until that date. You can also give the date a name.
Standard library only.

How to run it: python days_until.py 2026-12-25
With a name: python days_until.py 2026-12-25 Christmas

Dates are typed like this: YYYY-MM-DD (for example 2026-12-25). Only this form is accepted: 4 digits, a dash, 2 digits, a dash, 2 digits. The digits are 0 to 9. Blank characters before and after the date are ignored.

Most tests set their own "today", so they give the same answer every day. Unless a test says otherwise, today is 2026-12-16.

A few tests start the program as a real command, the way a person types it. Such a test cannot set "today", and the program gives nobody a way to set it. So the ones with a good date use the computer's real date and a date far in the future, 9999-12-31, and work out the number of days themselves. In the table, N stands for that number. If midnight passes while such a test runs, the answer for either day is accepted.

Words used here:
- Exit code: a number the program gives back when it ends. It tells other programs whether it worked: 0 means it worked, 1 means it failed.
- UTC: world time, the clock at Greenwich, England. In winter, UTC is 5 hours ahead of New York.
- Blank characters: spaces, tabs, line breaks, and the few rarer characters that Python also treats as blank.
- Argument: one thing you type after the program's name. What you type is split at spaces. If you put quotes around something, everything inside the quotes is one argument, spaces included.
- Normal output: the place where a program's answers go. Error output is a second place, meant for error messages. On a screen you see both.

## Requirements

| # | Requirement |
|---|-------------|
| 1 | For a future date, it says how many days are left, like this: "9 days until 2026-12-25." It says "1 day" for one day and "days" for any other number. It exits with code 0. |
| 2 | For today's date, it says the day is today, like this: "2026-12-16 is today." It exits with code 0. |
| 3 | For a past date, it says how many days ago it was, like this: "2026-12-10 was 6 days ago." It says "1 day" for one day and "days" for any other number. It exits with code 0. |
| 4 | It counts leap days correctly, and it knows which February 29s are real. |
| 5 | For bad input, it shows this message and does not crash: "Please type a real date like 2026-12-25." It exits with code 1. Bad input is any of these: no argument at all; a first argument that is not a real date in the accepted form (requirement 6); a name made only of dates (requirement 10). |
| 6 | The first argument is the date. Blank characters before and after it are ignored. Only the YYYY-MM-DD form is accepted. The year is 0001 to 9999; there is no year 0000. After the date you can type a name (requirements 8 to 10). |
| 7 | "Today" is the computer's own date, in its own time zone, when the program runs. |
| 8 | With a name, the answer says the name, and puts the date in brackets after it. For a future date: "9 days until Christmas (2026-12-25)." For today: "Christmas (2026-12-16) is today." For a past date: "Christmas (2026-12-10) was 6 days ago." The number of days, "1 day" or "days", and the exit code are the same as without a name. |
| 9 | The name is every argument after the first one, joined with one space between them. So a name can be several words, with or without quotes. Blank characters before and after the name are dropped. Each run of blank characters inside the name becomes one space. Apart from that, the name is shown exactly as the program receives it. Letters with accents and other non-English characters are allowed. A character that the computer's output cannot show is printed as a question mark. If nothing is left of the name, the program answers as if no name was typed. |
| 10 | A name does not change the rules for the date: the date comes first, and a bad date with a name is still bad input. A name made only of dates is bad input too. That means every word in the name is in the date form (4 digits, a dash, 2 digits, a dash, 2 digits, and nothing else), even if it is not a real date. A word is a part of the name between spaces. Two or more dates in a row are most likely a slip. This is checked after the name is joined and cleaned (requirement 9). A name with any other word in it is fine, such as Trip 2027-01-05. |
| 11 | Every answer is exactly one line on normal output, also when the input is bad. The program prints nothing else there, and nothing on error output. |

## Tests

Each test has one input and its own number. "The message" means requirement 5's message. The exit code is checked where the table gives one. The "Note" column explains a row; the program does not print it.

| Test | Proves | Today | Input | Expected output | Exit code | Note |
|------|--------|-------|-------|-----------------|-----------|------|
| 1.1 | 1 | 2026-12-16 | 2026-12-25 | 9 days until 2026-12-25. | 0 | |
| 1.2 | 1 | 2026-12-16 | 2026-12-17 | 1 day until 2026-12-17. | 0 | |
| 1.3 | 1, 6, 11 | The real date | 9999-12-31 | N days until 9999-12-31. | 0 | The program is started as a real command. |
| 2.1 | 2 | 2026-12-16 | 2026-12-16 | 2026-12-16 is today. | 0 | |
| 3.1 | 3 | 2026-12-16 | 2026-12-10 | 2026-12-10 was 6 days ago. | 0 | |
| 3.2 | 3 | 2026-12-16 | 2026-12-15 | 2026-12-15 was 1 day ago. | 0 | |
| 4.1 | 4 | 2028-02-28 | 2028-03-01 | 2 days until 2028-03-01. | | 2028 has a February 29. |
| 4.2 | 4 | 2026-12-16 | 2028-02-29 | 440 days until 2028-02-29. | | |
| 4.3 | 4 | 2026-12-16 | 2000-02-29 | 2000-02-29 was 9787 days ago. | | 2000 can be divided by 400, so it is a leap year. |
| 5.1 | 5 | 2026-12-16 | next tuesday | The message | 1 | |
| 5.2 | 5 | 2026-12-16 | 2026-02-30 | The message | 1 | |
| 5.3 | 4, 5 | 2026-12-16 | 2027-02-29 | The message | 1 | 2027 is not a leap year. |
| 5.4 | 4, 5 | 2026-12-16 | 2100-02-29 | The message | 1 | 2100 can be divided by 100 but not by 400, so it is not a leap year. |
| 5.5 | 5, 6 | 2026-12-16 | 20261225 | The message | 1 | |
| 5.6 | 5, 6 | 2026-12-16 | 2026-1-5 | The message | 1 | |
| 5.7 | 5, 6 | 2026-12-16 | (no date) | The message | 1 | |
| 5.8 | 5, 10 | 2026-12-16 | 2026-12-25 2026-12-26 (two dates) | The message | 1 | |
| 5.9 | 5, 11 | The real date | banana | The message | 1 | The program is started as a real command. |
| 5.10 | 5, 6, 11 | The real date | (no date) | The message | 1 | The program is started as a real command. |
| 5.11 | 5, 10, 11 | The real date | 2026-12-25 2026-12-26 (two dates) | The message | 1 | The program is started as a real command. |
| 5.12 | 5 | 2026-12-16 | banana | Please type a real date like 2026-12-25. | 1 | The sentence is written out in the test, word for word. The test also checks that this file has the same sentence, in quotes. |
| 5.13 | 5, 6 | 2026-12-16 | 2026-12-012 | The message | 1 | Extra characters after the date. |
| 5.14 | 5, 6 | 2026-12-16 | ٢٠٢٦-١٢-٢٥ (2026-12-25 typed in Arabic-Indic digits) | The message | 1 | Only the digits 0 to 9 count. |
| 5.15 | 5, 6 | 2026-12-16 | 2026-W52-5 | The message | 1 | A week date. Not the accepted form. |
| 5.16 | 5, 6 | 2026-12-16 | 0000-01-01 | The message | 1 | There is no year 0000. |
| 6.1 | 6 | 2026-12-16 | " 2026-12-25 " (in quotes, with a space before and after) | 9 days until 2026-12-25. | | |
| 6.2 | 6 | 2026-12-16 | The date as one argument, with a tab before it and a line break after it | 9 days until 2026-12-25. | 0 | |
| 7.1 | 7 | 2026-12-16 at 23:30 on the computer (already 2026-12-17 in UTC) | 2026-12-25 | 9 days until 2026-12-25. | | Skipped on Windows, where a test cannot set the time zone. |
| 7.2 | 7 | 2026-12-17 at 00:30 on a computer set to Tokyo time (still 2026-12-16 in UTC) | 2026-12-25 | 8 days until 2026-12-25. | 0 | Skipped on Windows, like 7.1. |
| 8.1 | 8 | 2026-12-16 | 2026-12-25 Christmas | 9 days until Christmas (2026-12-25). | 0 | |
| 8.2 | 8 | 2026-12-16 | 2026-12-17 Payday | 1 day until Payday (2026-12-17). | 0 | |
| 8.3 | 8 | 2026-12-16 | 2026-12-16 Payday | Payday (2026-12-16) is today. | 0 | |
| 8.4 | 8 | 2026-12-16 | 2026-12-10 Payday | Payday (2026-12-10) was 6 days ago. | 0 | |
| 8.5 | 8 | 2026-12-16 | 2026-12-15 Payday | Payday (2026-12-15) was 1 day ago. | 0 | |
| 8.6 | 8, 11 | The real date | 9999-12-31 Christmas | N days until Christmas (9999-12-31). | 0 | The program is started as a real command. |
| 9.1 | 9 | 2026-12-16 | 2027-01-01 New Year (two words, no quotes) | 16 days until New Year (2027-01-01). | 0 | |
| 9.2 | 9 | 2026-12-16 | 2027-01-01 "  New   Year  " (one argument in quotes: two spaces, New, three spaces, Year, two spaces) | 16 days until New Year (2027-01-01). | 0 | |
| 9.3 | 9 | 2026-12-16 | 2026-12-25 "" (an empty name in quotes) | 9 days until 2026-12-25. | 0 | |
| 9.4 | 9 | 2026-12-16 | 2026-12-25 "   " (a name of three spaces, in quotes) | 9 days until 2026-12-25. | 0 | |
| 9.5 | 9 | 2026-12-16 | 2026-12-24 christmas EVE! | 8 days until christmas EVE! (2026-12-24). | 0 | Capital letters and punctuation stay as typed. |
| 9.6 | 9 | 2026-12-16 | 2026-12-25 -party | 9 days until -party (2026-12-25). | 0 | A name may start with a dash. |
| 9.7 | 9 | 2026-12-16 | 2027-01-01, then one argument in quotes: a tab, New, a tab, Year, a line break, Party, a line break | 16 days until New Year Party (2027-01-01). | 0 | Tabs and line breaks in a name become one space each. |
| 9.8 | 9, 10 | 2026-12-16 | 2026-12-25 Trip 2027-01-05 | 9 days until Trip 2027-01-05 (2026-12-25). | 0 | A longer name that contains a date is fine. |
| 9.9 | 9, 11 | The real date | 9999-12-31 Noël | N days until Noël (9999-12-31). | 0 | The program is started as a real command. The test sets the output to UTF-8, which has every character, by setting PYTHONIOENCODING to utf-8. |
| 9.10 | 9, 11 | The real date | 9999-12-31 Noël | N days until No?l (9999-12-31). | 0 | The program is started as a real command. The test sets the output to plain ASCII, which has no ë, by setting PYTHONIOENCODING to ascii. |
| 10.1 | 5, 10 | 2026-12-16 | 2026-02-30 Party | The message | 1 | A bad date with a name. |
| 10.2 | 5, 10 | 2026-12-16 | Christmas 2026-12-25 | The message | 1 | The name comes first. |
| 10.3 | 5, 10 | 2026-12-16 | "2026-12-25 Christmas" (date and name inside one pair of quotes) | The message | 1 | The first argument is not only a date. |
| 10.4 | 5, 10 | 2026-12-16 | 2026-12-25 2026-02-30 | The message | 1 | The name is in the date form, though it is not a real date. |
| 10.5 | 5, 10 | 2026-12-16 | 2026-12-25 " 2026-12-26 " (the second date in quotes, with a space before and after) | The message | 1 | The name is cleaned first, then checked. |
| 10.6 | 5, 10 | 2026-12-16 | 2026-12-25 2026-12-26 2026-12-27 (three dates) | The message | 1 | |
| 10.7 | 5, 10 | 2026-12-16 | 2026-12-25 "2026-12-26 2026-12-27" (the second and third date inside one pair of quotes) | The message | 1 | Quotes make no difference. |
| 10.8 | 5, 10 | 2026-12-16 | 2026-12-25 2026-12-26 2026-02-30 2026-12-28 (four dates) | The message | 1 | The third one is in the date form, though it is not a real date. |
| 10.9 | 9, 10 | 2026-12-16 | 2026-12-25 2026-12-26 2026-12-27 Trip | 9 days until 2026-12-26 2026-12-27 Trip (2026-12-25). | 0 | One word is not a date, so the name is fine. |
| 10.10 | 9, 10 | 2026-12-16 | 2026-12-25 2026-12-26th | 9 days until 2026-12-26th (2026-12-25). | 0 | The name only starts like a date. It has extra letters, so it is not in the date form, and the name is fine. |
| 10.11 | 9, 10 | 2026-12-16 | 2026-12-25 2026-12-26 and 2026-12-27 (no quotes) | 9 days until 2026-12-26 and 2026-12-27 (2026-12-25). | 0 | The word in the middle of the name is not in the date form, so the name is fine. |

How the tests compare the output:
- Tests that start the program as a real command (1.3, 5.9, 5.10, 5.11, 8.6, 9.9, 9.10) take normal output and error output together and compare them exactly: the expected line, one line break, and nothing else. So any extra text on error output makes them fail. They cannot tell which of the two outputs the answer came from; the tests in the third group below check that.
- Tests 5.12, 5.13 and 5.14 compare normal output exactly. They do not look at error output.
- Tests 5.15, 5.16, 6.2, 7.2, 8.1 to 8.5, 9.1 to 9.8 and 10.1 to 10.11 compare normal output exactly, and check that error output is empty. They prove requirement 11 too, though the table names it only on the real-command rows.
- The 18 oldest tests (1.1, 1.2, 2.1, 3.1, 3.2, 4.1 to 4.3, 5.1 to 5.8, 6.1, 7.1) ignore blank characters at the start and end of normal output. They do not look at error output.
