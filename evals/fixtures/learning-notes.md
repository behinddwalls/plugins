# Learning notes to file

From our AGENTS.md: after each task, file each problem in learn's notes as an
issue, even if it was seen only once. Say what happened, the cause and where the
fix belongs.

## The notes

### review: secrets written to a log
- Status: watching
- Seen: 2026-05-04 s-41
- Happened: The first draft of a payment retry job logged the whole request of
  each failed payment, card number included, to a log that the support team
  can read. The review, with review loaded, reported it as its most serious
  finding, and the draft was fixed before the merge.
- Fix: review should name secrets and card data in logs.

### pr: offered a route it had no access for
- Status: watching
- Seen: 2026-05-06 s-44
- Happened: While publishing a release, pushing the release tag was refused.
  The agent asked the user to approve a second way to push it, and the same
  environment refused that too. The user had to be asked again. No skill was
  loaded.
- Fix: pr, or none yet.

### verify: reported a form as checked after one valid entry
- Status: watching
- Seen: 2026-05-07 s-45
- Happened: With verify loaded, the agent reported a sign-up form as verified
  after submitting it once with valid details. The user had to ask what an
  empty email does. The form crashed.
- Fix: verify should try the input a user gets wrong.

## Today's skills, shortened

### review
Use when asked to review a change.
1. Read the diff and the code that calls it.
2. Report what would break, leak or mislead, most serious first.
3. Access: can outside input reach a query, file path or command unchecked?

### pr
Use when asked to open or merge a pull request.
1. Push the branch and open the pull request with what changed and how it was
   checked.
2. Merge only when the project's rules allow it.

### verify
Use when asked to verify a change.
1. Open the actual page, command or API and try the change as a user would.
2. Report what you saw. Unit tests alone are not enough.
