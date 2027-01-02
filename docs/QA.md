# How Days Until is checked

> **The rules changed.** This project no longer follows AI-CQA. The rules are now in `CLAUDE.md`. Where this page disagrees with `CLAUDE.md`, `CLAUDE.md` is right. What this page says about AI-CQA is history. The requirements that already exist keep their "Proves" column. New ones get a "Test" column.

This page says how the program is tested and reviewed, and which rules a tool really enforces.

- **Process:** this project follows **AI-CQA version 3**. AI-CQA is the owner's process for building and checking apps with Claude. It is kept in a private repository, `ai-cqa`.
- **Setup so far:** Setup A0, the documents and rules, is done. Setup A1, the automatic checks and the lock on main, is built: all three groups, each with its own self-test. The short review that AI-CQA asks for at the end of a setup step is done. Its result is in [Issue 27](https://github.com/jeremy-wolff22/days-until/issues/27).
- **This repository is public.** Anyone can read its files, commits, pull requests and Issues. Nothing personal, and no password or key, may be put in any of them.

## Starting point

- The code was copied from an earlier practice repository, without its history. It was built before Setup A0.
- The owner approved the requirements. There is no separate brief (who it is for and why) and no design note.
- The requirements and the code did not get their independent review when they were written. AI-CQA asks for both. They were reviewed later: see the next section.

## The first independent review

It was done in session 3, before Setup A1, on main at `152aa39`. Two fresh reviewers on Claude Opus did it. Both reports are on [Issue 7](https://github.com/jeremy-wolff22/days-until/issues/7), word for word.

- **The requirements check** found 0 material and 6 minor problems. Material means serious; AI-CQA wants those fixed and re-checked. Minor ones are fixed or kept in an Issue.
- **The review of the code and tests** found 2 material and 4 minor problems.
  - Material 1: no test checked the real wording of the bad-input message. The tests borrowed the message from the program itself.
  - Material 2: no test ran the program the way a person types it.
- **Both material problems are fixed** by extra tests, in `test_extra.py`. A fresh reviewer reviewed six of them and found no material problem. The seventh was added after that review, to fix one of its minor findings. It was not part of that review.
- **The minor findings:**
  - Fixed: GitHub now runs the checks on pull requests too. Tests now cover extra characters after the date and digits that are not 0 to 9.
  - Three needed a change to the requirements: [Issue 21](https://github.com/jeremy-wolff22/days-until/issues/21), [Issue 5](https://github.com/jeremy-wolff22/days-until/issues/5), [Issue 8](https://github.com/jeremy-wolff22/days-until/issues/8). The owner approved new requirements in session 4, and session 5 put them here.
  - One is a choice the owner already made: see item 3 under "Where this project differs".

## Testing strategy

**Two commands.** Install the tools once with `python -m pip install -r requirements-dev.txt`.

| Command | What it runs |
|---|---|
| `python check.py fast` | The linter, the code layout check, the type check, and the search for switched-off checks |
| `python check.py full` | All of those, and all the tests |

- **The linter** (Ruff) looks for common mistakes in the code without running it.
- **The code layout check** (Ruff) makes sure the code is laid out in one fixed way.
- **The type check** (mypy) makes sure each value is the kind of thing the code says it is, for example a number and not text.
- **The search for switched-off checks** looks for marks that tell one of these tools to look away, and for lines in the GitHub workflow file that can hide a failed step. The workflow file tells GitHub what to run.
- **The tests:** 86 in all.
  - 18 in `test_days_until.py`: the 18 oldest rows of the Tests table in `REQUIREMENTS.md`, 1.1 to 7.1.
  - 7 in `test_extra.py`: rows 1.3 and 5.9 to 5.14. They came from the first independent review.
  - 31 in `test_name_the_date.py`: rows 5.15, 5.16, 6.2, 7.2 and 8.1 to 10.11. Most are for giving the date a name.
  - 30 in `test_check.py`: tests of `check.py` itself. They have no rows in the table.
- **Two checks are looser for one file.** For `test_days_until.py`, one linter style rule is off ([Issue 11](https://github.com/jeremy-wolff22/days-until/issues/11)), and the type check does not ask for type notes. The reason: those 18 tests must not be edited without an approved requirement change. Both settings are in `pyproject.toml`.
- **A hole is a failure.** The full check fails if any test is skipped, is marked "expected to fail", or if no test ran.
- **Same answer every day:** each test sets its own "today". The only exception is the seven tests that type the real command: they run on the computer's real date. The four that type a good date work out the expected answer themselves.
- **On GitHub:** the full check runs on every push and on every pull request, on Linux with Python 3.12.
- **Not run anywhere:** Windows and Mac. On Windows the full check fails. Two tests, 7.1 and 7.2, are skipped there, and a skipped test fails the check on purpose. Tests 8.6, 9.9 and 9.10 would most likely fail there too, because they compare the line ending exactly and Windows ends a line differently. That was seen in a simulation on Linux, not on Windows: [Issue 6](https://github.com/jeremy-wolff22/days-until/issues/6).
- **Known gaps** are kept in this repository's [GitHub Issues](https://github.com/jeremy-wolff22/days-until/issues).

### Which tests check each requirement

AI-CQA asks for a "Test" column beside each requirement. `REQUIREMENTS.md` has the same link the other way round: the "Proves" column in its Tests table. This is the same information, sorted by requirement:

| Requirement | Tests |
|---|---|
| 1 | 1.1, 1.2, 1.3 |
| 2 | 2.1 |
| 3 | 3.1, 3.2 |
| 4 | 4.1, 4.2, 4.3, 5.3, 5.4 |
| 5 | 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 5.10, 5.11, 5.12, 5.13, 5.14, 5.15, 5.16, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8 |
| 6 | 1.3, 5.5, 5.6, 5.7, 5.10, 5.13, 5.14, 5.15, 5.16, 6.1, 6.2 |
| 7 | 7.1, 7.2 |
| 8 | 8.1, 8.2, 8.3, 8.4, 8.5, 8.6 |
| 9 | 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7, 9.8, 9.9, 9.10, 10.9, 10.10, 10.11 |
| 10 | 5.8, 5.11, 9.8, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8, 10.9, 10.10, 10.11 |
| 11 | 1.3, 5.9, 5.10, 5.11, 8.6, 9.9, 9.10 |

If this table and `REQUIREMENTS.md` ever disagree, `REQUIREMENTS.md` is right. Requirement 11 is also checked by every test in `test_name_the_date.py`: `REQUIREMENTS.md` says how, under its Tests table.

### What Setup A1 left out

The owner approved leaving these out. AI-CQA lists some of them for Setup A1.

| Left out | Why |
|---|---|
| Tests of stored data, and tests of parts working together | The program stores nothing and is one small file |
| Tests in a web browser | There is no web page |
| Measuring coverage (how much of the code the tests run) | Not needed for a program this small |
| Windows, Mac and other Python versions | Not needed for a practice app |
| Checks on the owner's own computer before each commit | GitHub runs the checks instead |
| Probity, and hooks in Claude Code | See "The guard inside Claude Code" below |
| GitHub Pro, and a lock on `ai-cqa`'s main branch | Pro costs money. This repository does not need it, because it is public. `ai-cqa` is private and would need it |

## The lock on main

The owner set it in session 3. It is a GitHub setting, called a branch protection rule. It was read back from GitHub after it was saved.

- Main accepts a change only through a pull request.
- The check named "Full check" must have passed on that pull request.
- No approval by a second person is needed. There is no second person, and GitHub does not let anyone approve their own pull request.
- The rule holds for the owner too, as admin. There is no bypass.
- Nobody can force a push to main, or delete main.
- **It costs nothing,** because this repository is public. On a private repository, GitHub asks for GitHub Pro.

**What was tested:**
- A pull request with a test that fails on purpose: its check failed, and GitHub gave it the status "blocked". It was closed, not merged ([pull request 19](https://github.com/jeremy-wolff22/days-until/pull/19)).
- A pull request whose check passed: GitHub gave it the status "clean", which means it may be merged. That was [pull request 20](https://github.com/jeremy-wolff22/days-until/pull/20), before the merge test. The status was read from GitHub at that moment; GitHub keeps no record of it.

**What was not tested:** a push straight to main, and a try to merge the blocked pull request. Sessions are not allowed to do either. That GitHub refuses them is known from the setting, not from a try.

**The lock does not ask that a branch is up to date with main.** Two changes can each pass alone and still break main together. Step 9 of the release checklist covers this: after each merge, GitHub's full check must pass on main.

**One gap in the lock.** The check that must pass is made of files in this repository, and a pull request can change those files too. Changes like these can weaken the check without GitHub blocking them:

- a change to the GitHub workflow file, `check.py`, `pyproject.toml` or `requirements-dev.txt`;
- a new settings file for one of the tools, such as `ruff.toml` or `mypy.ini`;
- a change to `.gitignore`, the list of files Git leaves out. The linter skips the files named there;
- a new Python file named after a tool, such as `ruff.py` or `mypy.py`. Python then runs that file in place of the real tool;
- a test file that is changed or deleted.

**These are examples. The list is not complete, and cannot be:** reviewers found a new kind each time they looked. So the rule is wider than the list. Every file a pull request changes, adds or deletes gets looked at, and a file nobody expected is a reason to stop and ask.

One such change was tried on a test branch: the full check step was told to hide its own result. The log said FAILED, but [GitHub showed a pass](https://github.com/jeremy-wolff22/days-until/actions/runs/53119064022). So the lock only holds if somebody reads the changes. The user guide below says how.

## The merge test

AI-CQA asks: can Claude still merge its own pull request, once main is locked?

- **Result: yes.** In session 3 the owner said yes to one try. Claude sent GitHub one request to merge [pull request 20](https://github.com/jeremy-wolff22/days-until/pull/20), a small change to the README whose check had passed. GitHub merged it.
- Nothing stopped it: no permission check in Claude Code, and no rule on GitHub.
- GitHub lists that merge as made by the owner's account. Claude works through that account, so GitHub's record does not show who really did it.
- **So "Claude never merges" depends on instructions only.** The lock stops a change whose check failed. It does not stop Claude from merging a change whose check passed.

## The guard inside Claude Code

AI-CQA asks for a tool inside Claude Code that stops Claude at the moment it breaks a rule: Probity, or a few small hooks. A hook is an automatic rule that runs before Claude changes a file or runs a command. This project has neither.

- **Probity** was not used. Its rule "write the test before the code" is judged by an AI, and AI-CQA allows only its fixed rules. It also needs a second programming language. And it is built on hooks, so the next point holds for it too.
- **Hooks kept in this repository do not run.** A Claude Code cloud session that has two repositories attached does not run the hooks of either. Every session on this project has two, because each one attaches `ai-cqa` as well. This was tested with a harmless probe: [Issue 16](https://github.com/jeremy-wolff22/days-until/issues/16).
- **A hook in the session's top folder did run** in that probe. It was not chosen, because that folder is outside the repository. Nothing kept in this repository can put a hook there. A setup script in the cloud settings might do it. That was not tried.
- **What the owner chose instead:** "don't switch off a check" was put into the check that GitHub runs. That is the search for switched-off checks. Other rules are still not covered by any tool: for example "write the test before the code", never merging, and never deleting a test.
- **What this means:** no rule is enforced at the moment Claude edits a file. Rules are enforced later, when GitHub runs the check on the pull request.

## Which rules a tool enforces

- **Enforced** means a tool stops the rule from being broken.
- **Partly enforced** means a tool stops some ways of breaking it. The "Why" column says which.
- **Instructions only** means it depends on Claude, or the owner, following the rule.

Everything a tool enforces here, it enforces through the full check and the lock on main. So every "Enforced" below has the gap named under "The lock on main": it holds as long as every changed, added or deleted file is looked at.

### Testing rules

| Rule | Today | Why |
|---|---|---|
| Never delete, skip, disable, weaken or edit a test just to make failing code pass | Partly enforced | Skipping is stopped: the full check fails if a test is skipped or marked "expected to fail". Deleting, weakening or editing a test is not stopped. It shows in the pull request's changed files. |
| Change a test's expected result only after an approved requirement change, and explain it | Instructions only | A tool can't tell whether a change was approved. |
| Never change the requirements to fit wrong code | Instructions only | This needs judgment. |
| Never say a test passed without evidence | Instructions only | GitHub's run gives the evidence, but nothing forces a report to link to it. |
| Report passed, failed, skipped, blocked, flaky and not-run tests separately | Instructions only | Reports are written by Claude. The full check prints how many tests ran, passed, failed and were skipped. Flaky means a test needed a second run to pass. |
| Don't hide failures with retries, fake parts or silenced errors | Partly enforced | The search stops the marks it knows: comments that make a tool look away, and workflow lines that can hide a failed step. It cannot know every way. Retries, silenced errors and fake parts inside the code or inside a test are not looked for. |
| Test what the program does, not just that its parts exist | Instructions only | This needs judgment. The reviewer checks it. |
| Show that each new test fails without the change, or say why not | Instructions only | No tool checks this. The tool that could is Probity, and its rule for this is judged by an AI. |
| Don't treat a coverage number as proof | Instructions only | This is about how results are described. Coverage is not measured here. |
| Use safe test data, and never real passwords or real data | Instructions only | No tool checks this. The risk is low: the program stores nothing and uses no accounts. |
| Never change the test setup, the GitHub test run or the rules that block a merge to get around a failure | Partly enforced | The search stops the changes it knows, and wants the full check step to be in the workflow file with nothing added. A change to `pyproject.toml`, to `check.py` or to the lock's settings is not stopped. `CLAUDE.md` tells every session never to change a GitHub setting. That is an instruction, not a tool. Whether Claude's access could change the lock was not tested. |
| Never accept a failed check in silence, or call unfinished checking finished | Partly enforced | GitHub blocks the merge of a pull request whose full check failed. What a report says still depends on Claude. |

### Process rules

| Rule | Today | Why |
|---|---|---|
| Every change passes the automatic checks before it joins main | Enforced | The lock on main. Tested with a pull request that failed on purpose. |
| All changes go through a branch and a pull request, never straight to main | Enforced | The lock on main. Read back from GitHub's setting; a push straight to main was not tried. |
| A change in how the program behaves goes through the full workflow and the independent review | Instructions only | No tool can tell what kind of change it is. |
| The owner approves before anything goes live | Instructions only | Nothing on GitHub requires an approval, and the lock asks for none. |
| Claude never merges its own pull request | Instructions only | Tested: Claude can merge. See "The merge test". |
| AI-CQA stays independent: no app changes it | Instructions only | Apps are told to attach `ai-cqa` read-only. |
| `ai-cqa` itself is protected | Instructions only | Read-only access and a lock on its main branch are the two guards AI-CQA names, and both are only partial guards. Here neither was in place in session 3. Its main branch is not locked: it is private, and a lock there needs GitHub Pro. And `ai-cqa` came attached by the session's own setup, with access that looked like write access. That was not tested, and nothing was written there. |

## Where this project differs from AI-CQA version 3

**Decided by the owner:**

1. **Requirements are written and reviewed in AI-CQA chats, not here.** Sessions in this repository build what those requirements say.
   - This overrides a rule in AI-CQA section 10, which says AI-CQA chats never read an app's content.
   - The requirements file itself stays in this repository, as AI-CQA section 2 asks.
   - The order is: the requirements are written, then checked independently, then approved by the owner. The independent check comes before the approval. Only approved text is brought here.
   - The requirements that existed already were the exception: their independent check came after the approval, and it ran in a session here. See "The first independent review".
   - How approved requirements get here: the owner pastes the approved text into a session, which saves it word for word. The session then compares the file with the pasted text, and the owner looks it over in the pull request.
2. **The reviewer's instructions and the report template are drafts, being tried here first.** AI-CQA expects them to be in `ai-cqa` already. Until they are, the owner pastes them into each session. They are not kept in this repository.
3. **The requirements have no "Test" column.** The "Proves" column gives the same link the other way round, as explained above. The owner chose to leave the file as it is during Setup A0.
4. **No Probity and no hooks.** The search for switched-off checks takes their place, as far as it can. See "The guard inside Claude Code".
5. **No GitHub Pro.** The repository was made public instead, so the lock on main is free. `ai-cqa`'s main branch stays unlocked.
6. **Parts of Setup A1 were left out.** See "What Setup A1 left out".
7. **Session 3 ran on Claude Fable, apart from the reviewers.** AI-CQA section 9 names Opus for plans, documents and reports, and Sonnet for wording changes. The owner's plan for the session put all of these on Fable. The independent reviewers ran on Opus, as AI-CQA asks.

**Not decided, only how things are:**

8. **There is no brief for the program as a whole, and no design note.** Only the feature "name the date" has a brief: `docs/BRIEF-name-the-date.md`. AI-CQA makes these its stages 1 and 3. No next step is planned. The owner has not yet chosen between accepting this and planning the work; it is a question for the next AI-CQA chat.
9. **The code was built before Setup A0.** AI-CQA expects Setup A0 to come first. This is also why the first independent review came late.
10. **`ai-cqa` was not attached read-only in session 3.** AI-CQA asks for read-only access. The session's own setup attached it, and the access looked like write access. Nothing was written there. See the last row of the process rules.
11. **The reviewers were not fully cut off.** Each reviewer is a fresh helper that gets only the files it needs. But each one reported that its session also showed it this project's `CLAUDE.md`, and some saw a few lines of the session's chat. None said it used them.

## Release checklist

The program is not installed anywhere. "Release" means a change joins main.

1. The change matches approved requirements.
2. GitHub's full check passed for the exact version being merged. GitHub blocks the merge if it did not.
3. Every file the pull request changes, adds or deletes was looked at, and none was unexpected. The changes that can weaken the check were read line by line. "The lock on main" gives examples of those; its list is not complete.
4. If behavior changed: the independent review is done, and its serious findings are fixed and re-checked.
5. The report is written, and says what was not tested.
6. `REQUIREMENTS.md`, `README.md` and this page still match the program.
7. No personal details, passwords or keys are in the files, the commits or the pull request.
8. The owner approves, and merges the pull request. Claude does not merge.
9. After the merge: GitHub's full check passes on main, and the command in `REQUIREMENTS.md` works when typed.

## User guide for the owner

**Use the program.** In a terminal (the window where you type commands), go to the project's folder and type `python days_until.py 2026-12-25`, with your own date. To give the date a name, type it after the date: `python days_until.py 2026-12-25 Christmas`.

**Look over a pull request** (a proposed change):
1. Read Claude's report. "Ready for release" and "Your action" come first.
2. Open the "Files changed" tab. Check that only the files you expect are there. If there is a file you did not expect, stop and ask Claude why it is there.
3. Be extra careful if the list has one of these. They are examples, not a complete list:
   - anything in `.github`, or `check.py`, `pyproject.toml`, `requirements-dev.txt` or `.gitignore`;
   - a new settings file, such as `ruff.toml` or `mypy.ini`;
   - a new file named after a tool, such as `ruff.py` or `mypy.py`;
   - a test file that was changed or deleted. Test files start with `test_`.

   Files like these decide what the check checks. Ask Claude to explain each changed line, and don't merge until it makes sense to you.
4. On the "Conversation" tab, look for a green check mark next to "Full check". If the check failed or has not run, GitHub greys out the merge button. Don't look for a way around that; ask Claude.
5. If you are happy, merge it yourself.

**Write down an idea.** Ask Claude to open a GitHub Issue: "parking lot" for an idea about this program, "AI-CQA idea" for an idea about the process.

**If something looks wrong,** tell Claude what you typed, what you saw, and what you expected.
