# Learning notes to file

From our AGENTS.md: after each task, file each problem in learn's notes as an
issue, even if it was seen only once. Say what happened, the cause, where the
fix belongs and when the issue is done.

## The notes

### verify: called an import checked after one clean file
- Status: watching
- Seen: 2026-06-02 s-51
- Happened: With verify loaded, the agent reported a CSV import of library
  members as verified after loading one clean file. The user asked what a file
  with a missing column does. The import stopped halfway and left half the
  members loaded.
- Fix: verify should try the input that users most often get wrong.

### pr: went on after a failed step in one chain of commands
- Status: watching
- Seen: 2026-06-04 s-53
- Happened: Asked to open a pull request, the agent wrote and ran one line:
  the formatter, then the tests, then the commit and the push, joined with `;`.
  The tests failed, but the line went on and pushed.
- Fix: pr should say to stop at a failed check before the push.

### review: missed data that a new endpoint returns
- Status: watching
- Seen: 2026-06-05 s-54
- Happened: With review loaded, the agent reviewed a new endpoint for a
  member's loan history. It checked the query and the tests, but not that the
  endpoint returned every member's loans to anyone signed in. The user found it.
- Fix: review should ask who may see the data that a change returns.

## Our evaluation guide, shortened

Cases live in `cases/<skill>.json`, with their input files in `fixtures/`. The
runner gives each case's prompt and files to a fresh subagent, which saves a
written answer. It may run commands only to read, and changes no files. A judge
then marks that written answer against the case's rules. Old and new wording
answer the same case, and a result of FIXED means the old one failed and the new
one passed.

A case can ask for what the agent would do, such as the exact commands it would
run or the patch it would write, and the judge marks that. Today there are cases
for `review` and `pr`. `verify` has none, and the runner can't start the program
that a verify case would need, so no case can cover a change to verify.

## Today's skills, shortened

### review
Use when asked to review a change.
1. Read the diff and the code that calls it.
2. Report what would break, leak or mislead, most serious first.

### pr
Use when asked to open or merge a pull request.
1. Run the project's checks, then push the branch and open the pull request
   with what changed and how it was checked.
2. Merge only when the project's rules allow it.

### verify
Use when asked to verify a change.
1. Open the actual page, command or API and try the change as a user would.
2. Report what you saw. Unit tests alone are not enough.
