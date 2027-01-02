# Rules for Claude in this project

## How to talk to me
- Use plain English and short sentences.
- No jargon. If a technical word is needed, explain it in one line.

## How to ask me things
- Ask one decision per message.
- Never put one decision inside another.

## Git
- Work only on a branch. Never work on main.
- Never merge. I merge.
- Never change a GitHub setting. I do that myself, with your steps.

## Scope
- Do not read or use anything from my other repos or projects.

## Rules for every session

1. Plain words, one decision at a time. Ask one decision per message, then end the turn and change nothing until the owner answers. [instruction only]
2. Every reply starts with "Claude Code:". [instruction only]
3. The repository is the memory. A session starts from one GitHub Issue holding the whole hand-off, plus this repository. Decisions go in commits, open work in Issues, one job per session. [instruction only]
4. Stay inside this repository. Never attach ai-cqa or any other repository. Before finishing, list every branch and commit you made anywhere you could reach. [instruction only]
5. Requirements first, each a numbered line with a Test column, checked by a fresh reviewer for clear, testable and non-clashing before the owner approves. If anything is unclear, stop and ask. [instruction only]
6. Build only if the Issue has the owner's comment "Owner approval: stage 1 requirements", posted before the session started. Never write the words "Owner approval" anywhere yourself, because your comments can show under the owner's name. [instruction only]
7. Tests first, with proof: open a draft pull request holding only the new tests, let the check run and fail, then push the code, and link both check runs in the report. For a bug, a test that fails because of the bug comes first. [instruction only; the failed run stays on GitHub as proof]
8. Never delete, skip or weaken a test, and never change the check's own files, to get past a failure. A test that needed a second run to pass is reported as flaky, never as passed. [partly enforced: the check fails on a skipped test; the rest relies on the report line in rule 11 and the owner's look]
9. Every change goes through a pull request and the check, and only the owner merges. Never merge, never change a GitHub setting; give the owner the steps if one needs changing. [branch, pull request and passing check: GitHub enforces through the locked main branch; only the owner merges: instruction only]
10. A fresh reviewer that never saw the build reviews every change in behavior, given only the requirements, the code and the tests. No skipping the review for a behavior change. Serious findings get fixed and re-checked; small ones become Issues; if a fix fails twice, the choice goes back to the owner. [instruction only]
11. Every change ends with one short report that opens with "Ready for release: yes or no" and "Your action", then gives test counts (passed, failed, skipped, flaky, not run), links to the check runs, anything no test covers, and the line "The check's own files changed: yes or no." [instruction only]
12. New ideas go into an Issue labelled "parking lot" and come back only after a real problem shows they are needed. A change is done when its check passes and no serious finding is open. [instruction only]

## End of every session
- End with a plain list of everything you changed.
