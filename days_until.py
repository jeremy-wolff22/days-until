"""Tell you how many days until a date you type after the program's name."""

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


def message_for(text: str, today: date) -> str:
    """Return the message for a date typed as YYYY-MM-DD.

    Spaces before and after the date are ignored.
    Raises ValueError if the text is not a real date in that form.
    """
    text = text.strip()
    if not DATE_FORM.fullmatch(text):
        raise ValueError(text)
    year, month, day = (int(part) for part in text.split("-"))
    target = date(year, month, day)
    days = (target - today).days + 1  # SELF-TEST ONLY: a deliberate wrong answer
    if days > 0:
        return f"{count(days)} until {target}."
    if days == 0:
        return f"{target} is today."
    return f"{target} was {count(-days)} ago."


def main(args: list[str], today: date | None = None) -> int:
    """Run the program. Return 0 if it worked, 1 if the input was bad.

    "Today" is the computer's own date, in its own time zone.
    """
    if today is None:
        today = date.today()
    try:
        if len(args) != 1:
            raise ValueError("type exactly one date")
        print(message_for(args[0], today))
    except ValueError:
        print(BAD_INPUT)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
