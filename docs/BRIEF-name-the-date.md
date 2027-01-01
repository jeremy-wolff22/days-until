# Brief: name the date

**Who uses it.** One person at a command line who wants to know how far away a day is.

**The problem.** The answer shows only the date. If you check several dates, "9 days until 2026-12-25" does not say what the day is for.

**What it does.**
- You can type a name after the date: python days_until.py 2026-12-25 Christmas
- The answer then says the name, with the date in brackets: "9 days until Christmas (2026-12-25)."
- It works the same for today and for past dates.
- A name can be several words, with or without quotes.
- Without a name, everything works as before.

**What it does not do.**
- It does not remember names or dates. Nothing is saved.
- It does not know any holidays. You always type the date.
- It takes one date and one name at a time.
- No network, and nothing outside Python's standard library.
