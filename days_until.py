"""Tell you how many days until a date you type after the program's name.

You can type a name for the date after it.
"""

from __future__ import annotations

import re
import sys
from datetime import date

BAD_INPUT = "Please type a real date like 2026-12-25."

# Only this form is accepted: 4 digits, a dash, 2 digits, a dash, 2 digits.
DATE_FORM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def count(days: int) -> str:
    """Return "1 day" for one day and "N days" for any other number."""
    return "1 day" if days == 1 else f"{days} days"


def clean_name(words: list[str]) -> str:
    """Join the words of a name with one space between them.

    Blank characters before and after the name are dropped, and each run
    of them inside it becomes one space. The answer is "" if nothing is left.
    """
    return " ".join(" ".join(words).split())


def message_for(text: str, today: date, name: str = "") -> str:
    """Return the message for a date typed as YYYY-MM-DD.

    Blank characters before and after the date are ignored. With a name,
    the message says the name and puts the date in brackets after it.
    Raises ValueError if the text is not a real date in that form.
    """
    text = text.strip()
    if not DATE_FORM.fullmatch(text):
        raise ValueError(text)
    year, month, day = (int(part) for part in text.split("-"))
    target = date(year, month, day)
    what = f"{name} ({target})" if name else f"{target}"
    days = (target - today).days
    if days > 0:
        return f"{count(days)} until {what}."
    if days == 0:
        return f"{what} is today."
    return f"{what} was {count(-days)} ago."


def show(line: str) -> None:
    """Print one line on normal output.

    A character that the output cannot show is printed as a question mark.
    """
    encoding = getattr(sys.stdout, "encoding", None)
    if encoding:
        line = line.encode(encoding, errors="replace").decode(encoding)
    print(line)


def main(args: list[str], today: date | None = None) -> int:
    """Run the program. Return 0 if it worked, 1 if the input was bad.

    The first argument is the date. Every argument after it is the name.
    "Today" is the computer's own date, in its own time zone.
    """
    if today is None:
        today = date.today()
    try:
        if not args:
            raise ValueError("no date was typed")
        name = clean_name(args[1:])
        ends = name.split()[:1] + name.split()[-1:]
        if name and all(DATE_FORM.match(word) for word in ends):
            raise ValueError("the name is made only of dates")
        show(message_for(args[0], today, name))
    except ValueError:
        print(BAD_INPUT)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
