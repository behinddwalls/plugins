# Our notes and skills

## Notes so far

### implement: no example in the help text
- Status: watching
- Seen: 2026-01-14 s-03
- Happened: a new flag had no usage example, and the user asked for one

### implement: user had to ask how to call the new option
- Status: watching
- Seen: 2026-02-09 s-08
- Happened: an option was added without showing a command that uses it

### verify: tested only with an empty database
- Status: fixed
- Seen: 2025-11-20 s-01
- Happened: the check missed a crash on existing rows

## The skills in use

### implement

1. Read the request and the nearby code.
2. Never print a secret, even in a debug log.
3. Make the smallest change that works and add a test.
4. Before editing, look at the code around the change and at what was asked.
5. Run the tests, then report the outcome.

### verify

1. Open the actual page, command or API and try the change as a user would.
2. Try it on existing data, not only on an empty database.

## Session s-11, 2026-03-20

Skills loaded: implement

**User:** Add a --since option to the report command.

**Assistant:** Added, with a test. All tests pass, and I ran it on last month's
data. Example: `report --since 2026-02-01`.

**User:** Great, thanks.
