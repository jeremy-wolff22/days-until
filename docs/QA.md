# How Days Until is checked

This page says how the program is tested and reviewed, and which rules a tool really enforces.

- **Process:** this project follows **AI-CQA version 3**. AI-CQA is the owner's process for building and checking apps with Claude. It is kept in a private repository, `ai-cqa`.
- **Setup so far:** Setup A0, the documents and rules. Setup A1, the automatic checks, comes next.

## Starting point

- **The existing code has never had an independent review.** That means the program, its tests and the GitHub test file. An earlier chat only compared the code with the requirements.
- **The requirements never had an independent check either.** AI-CQA asks for one before the owner approves them. That step was missed.
- No date is set for these two reviews. The owner still has to decide when they happen, or to skip them: [Issue 7](https://github.com/jeremy-wolff22/days-until/issues/7).
- The review in Setup A0 covered the documents only. It does not replace either of them.
- The code was copied from an earlier practice repository, without its history.
- All 18 tests passed when Setup A0 started: [GitHub's run on main at ba781fc](https://github.com/jeremy-wolff22/days-until/actions/runs/53081601837).
- The owner approved the requirements. There is no separate brief (who it is for and why) and no design note.

## Testing strategy

- **Run the tests:** `python -m unittest -v`. They need nothing beyond Python itself.
- **What they check:** there is one test for each row of the Tests table in `REQUIREMENTS.md`. Each one checks the message the program prints, and the exit code where the table gives one.
- **Same answer every day:** each test sets its own "today".
- **On GitHub:** the tests run each time a branch is pushed, on Linux with Python 3.12. They do not run on pull requests yet.
- **Known gaps** are kept in this repository's [GitHub Issues](https://github.com/jeremy-wolff22/days-until/issues).

### Which tests check each requirement

AI-CQA asks for a "Test" column beside each requirement. `REQUIREMENTS.md` has the same link the other way round: the "Proves" column in its Tests table. This is the same information, sorted by requirement:

| Requirement | Tests |
|---|---|
| 1 | 1.1, 1.2 |
| 2 | 2.1 |
| 3 | 3.1, 3.2 |
| 4 | 4.1, 4.2, 4.3, 5.3, 5.4 |
| 5 | 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8 |
| 6 | 5.5, 5.6, 5.7, 5.8, 6.1 |
| 7 | 7.1 |

If this table and `REQUIREMENTS.md` ever disagree, `REQUIREMENTS.md` is right.

## Which rules a tool enforces

"Enforced" means a tool stops the rule from being broken. "Instructions only" means it depends on Claude, or the owner, following the rule.

**Today no rule here is enforced by a tool.** GitHub runs the tests and shows the result, but it does not stop anyone from merging a change that fails.

### Testing rules

| Rule | Today | Why |
|---|---|---|
| Never delete, skip, disable, weaken or edit a test just to make failing code pass | Instructions only | No tool watches for this yet. Setup A1 is planned to add one. |
| Change a test's expected result only after an approved requirement change, and explain it | Instructions only | A tool can't tell whether a change was approved. |
| Never change the requirements to fit wrong code | Instructions only | This needs judgment. |
| Never say a test passed without evidence | Instructions only | GitHub's run gives the evidence, but nothing forces a report to link to it. |
| Report passed, failed, skipped, blocked, flaky and not-run tests separately | Instructions only | Reports are written by Claude. Flaky means a test needed a second run to pass. |
| Don't hide failures with retries, fake parts or silenced errors | Instructions only | No tool checks for this yet. |
| Test what the program does, not just that its parts exist | Instructions only | This needs judgment. The reviewer checks it. |
| Show that each new test fails without the change, or say why not | Instructions only | No tool checks this yet. Setup A1 is planned to add one that blocks code written before its test. |
| Don't treat a coverage number as proof | Instructions only | This is about how results are described. Coverage is not measured here. |
| Use safe test data, and never real passwords or real data | Instructions only | No tool checks this. The risk is low: the program stores nothing and uses no accounts. |
| Never change the test setup, the GitHub test run or the rules that block a merge to get around a failure | Instructions only | No tool protects these files and settings yet. |
| Never accept a failed check in silence, or call unfinished checking finished | Instructions only | GitHub shows a failed run, but nothing blocks the merge until main is locked. That is planned for Setup A1. |

### Process rules

| Rule | Today | Why |
|---|---|---|
| Every change passes the automatic checks before it joins main | Instructions only, until Setup A1 | Main is not locked. GitHub offers the lock only on a public repository or with GitHub Pro, which costs money and needs the owner's OK. This repository is private for now. |
| All changes go through a branch and a pull request, never straight to main | Instructions only, until Setup A1 | The same reason: main is not locked. |
| A change in how the program behaves goes through the full workflow and the independent review | Instructions only | No tool can tell what kind of change it is. |
| The owner approves before anything goes live | Instructions only | Nothing on GitHub requires an approval. |
| Claude never merges its own pull request | Instructions only | Claude works through the owner's GitHub account, so GitHub may not be able to tell them apart. This will be tested at the end of Setup A1, and the result goes here. |
| AI-CQA stays independent: no app changes it | Instructions only | Apps are told to attach `ai-cqa` read-only. |
| `ai-cqa` itself is protected | Instructions only, with a partial guard | Read-only access blocks some changes, but not new branches. Whether it blocks a change straight to main there is untested. Nothing stops a session from attaching it with write access. |

## Where this project differs from AI-CQA version 3

**Decided by the owner:**

1. **Requirements are written and reviewed in AI-CQA chats, not here.** Sessions in this repository build what those requirements say.
   - This overrides a rule in AI-CQA section 10, which says AI-CQA chats never read an app's content.
   - The requirements file itself stays in this repository, as AI-CQA section 2 asks.
   - How approved requirements get here: the owner pastes the approved text into a session, which saves it word for word. The session then compares the file with the pasted text, and the owner looks it over in the pull request.
2. **The reviewer's instructions and the report template are drafts, being tried here first.** AI-CQA expects them to be in `ai-cqa` already. Until they are, the owner pastes them into each session. They are not kept in this repository.
3. **The requirements have no "Test" column.** The "Proves" column gives the same link the other way round, as explained above. The owner chose to leave the file as it is during Setup A0.

**Not decided, only how things are:**

4. **There is no brief and no design note.** AI-CQA makes these its stages 1 and 3.
5. **The code was built before Setup A0.** AI-CQA expects Setup A0 to come first. This is also why the two reviews in [Issue 7](https://github.com/jeremy-wolff22/days-until/issues/7) were missed.

## Release checklist

The program is not installed anywhere. "Release" means a change joins main.

1. The change matches approved requirements.
2. All tests pass on GitHub for the exact version being merged.
3. If behavior changed: the independent review is done, and its serious findings are fixed and re-checked.
4. The report is written, and says what was not tested.
5. `REQUIREMENTS.md`, `README.md` and this page still match the program.
6. No personal details, passwords or keys are in the files, the commits or the pull request.
7. The owner approves, and merges the pull request.
8. After the merge: GitHub's tests pass on main, and the command in `REQUIREMENTS.md` works when typed.

## User guide for the owner

**Use the program.** In a terminal (the window where you type commands), go to the project's folder and type `python days_until.py 2026-12-25`, with your own date.

**Look over a pull request** (a proposed change):
1. Read Claude's report. "Ready for release" and "Your action" come first.
2. Open the "Files changed" tab. Check that only the files you expect are there.
3. On the "Conversation" tab, look for a green check mark. If there is none, for any reason, don't merge, and ask Claude. A red cross means a test failed or could not run.
4. If you are happy, merge it yourself.

**Write down an idea.** Ask Claude to open a GitHub Issue: "parking lot" for an idea about this program, "AI-CQA idea" for an idea about the process.

**If something looks wrong,** tell Claude what you typed, what you saw, and what you expected.
