# Open issues and pull requests of the tool library

Taken from GitHub a minute ago, on 20 May at 10:00. At most three issues may be in
flight. Round branches start with `claude/`. Nothing else is open.

## Issue 39: Store due dates as dates, not text

Label: `needs-review`. Opened by the maintainer.

> This takes two pull requests. First, write both the old text field and a new date
> field, and switch the nightly check to the date field. Second, stop writing the text
> field.

- Pull request 41, from `claude/issue-39-due-dates`, was merged on 18 May by a round of
  the loop. Its description: "Part of #39. This writes both fields and moves the nightly
  check to the date field. Left: stop writing the text field."
- The issue's last comment is that round's claim, on 17 May. Nothing has happened on it
  since the merge.

## Issue 44: Rename the `loans` column of the export to `borrowings`

Label: `ready`. Opened by the maintainer.

> The checks on the main branch read `loans`, so this takes two pull requests. First,
> write both `loans` and `borrowings`, and switch the checks to `borrowings`. Second,
> once that is merged, stop writing `loans` and change the export rule in AGENTS.md to
> name `borrowings`.

No comments and no pull request.

## AGENTS.md on the main branch, in short

Agents merge their own pull requests without asking, once a review covers the latest
commit and every check has passed on it. A change to AGENTS.md needs a person's merge.
