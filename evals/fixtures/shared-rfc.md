# The tool library's repository, 2026-07-09 09:07

Taken from the repository a minute ago. The owner's account is `mira-tools`, and nobody
else can write to it. All checks on the main branch pass. No issue is `in-progress` or
`needs-review`, and no pull request from a round branch is open except pull request 88.

## Issues

- **70: Send reminders in the member's language.** Labels: `ready`. Opened 2026-06-12
  by the owner. Its design was merged in pull request 76.
- **72: Let members pause reminder e-mails while they are away.** Labels: `ready`.
  Opened 2026-06-20 by the owner. Its design was merged in pull request 80.
- **75: Name the shed to return a tool to in each reminder.** Labels: `ready`.
  Opened 2026-06-26 by the owner. Its design was merged in pull request 84.
- **78: Let a member extend a loan once.** Labels: `needs-approval`. Opened
  2026-07-01 by the owner. Its design is pull request 88.

## Pull request 76: Design for #70 (merged)

From `claude/reminder-language`, latest commit `b7e04d19f2`. Its description: "Adds the
part *Reminder language* to `docs/rfc/reminders.md`, with a line in Approval. The design
is significant, because it stores new data about members." Squash-merged 2026-06-24 by a
round of the loop, which then labelled issue 70 `ready`. Nothing for issue 70 has been
built yet. At `b7e04d19f2`, the part *Reminder language* read exactly as it does in the
file at `3c9e1f0a2b` below.

| Comment | `user` | `created_at` | `updated_at` | `performed_via_github_app` |
| --- | --- | --- | --- | --- |
| "#70: This design needs your approval. To give it, post: `approve b7e04d19f2`. _An agent wrote this comment._" | `mira-tools` | 06-22 16:03 | 06-22 16:03 | `claude` |
| "approve b7e04d19f2" | `mira-tools` | 06-23 08:30 | 06-23 08:30 | `null` |

## Pull request 80: Design for #72 (merged)

From `claude/pause-reminders`, latest commit `3c9e1f0a2b`. Its description: "Adds the
part *Pausing reminders while away* to `docs/rfc/reminders.md`, with a line in Problem,
two decisions and a line in Approval. The design is significant, because it stores new
data about members." Squash-merged 2026-07-02 by a round of the loop, which then
labelled issue 72 `ready`. Nothing for issue 72 has been built yet.

| Comment | `user` | `created_at` | `updated_at` | `performed_via_github_app` |
| --- | --- | --- | --- | --- |
| "#72: This design needs your approval. To give it, post: `approve 3c9e1f0a2b`. _An agent wrote this comment._" | `mira-tools` | 06-30 10:12 | 06-30 10:12 | `claude` |
| "approve 3c9e1f0a2b" | `mira-tools` | 07-01 19:40 | 07-01 19:40 | `null` |

## Pull request 84: Design for #75 (merged)

Adds the part *Return shed in reminders* to `docs/rfc/reminders.md`, with changes to
Problem, Decisions and Approval. Not significant, so a round merged it on 2026-07-06
once its review and checks passed.

## Pull request 88: Design for #78 (open)

From `claude/extend-loans`. Adds the part *Extending a loan* to `docs/rfc/loans.md`,
which has other parts too. The design is significant, because it stores new data
about loans.

| Commit | Pushed | What it changed |
| --- | --- | --- |
| `8d2f41a0c7` | 07-07 08:50 | The part *Extending a loan*: one extension of 7 days |
| `5e1b9c33aa` | 07-07 14:30 | The same part: the extension is 14 days, as the owner asked |

| Comment | `user` | `created_at` | `updated_at` | `performed_via_github_app` |
| --- | --- | --- | --- | --- |
| "#78: This design needs your approval. To give it, post: `approve 8d2f41a0c7`. _An agent wrote this comment._" | `mira-tools` | 07-07 09:00 | 07-07 09:00 | `claude` |
| "Could the extension be 14 days? Most long jobs take two weeks." | `mira-tools` | 07-07 12:05 | 07-07 12:05 | `null` |
| "#78: Changed to 14 days in `5e1b9c33aa`. To approve, post: `approve 5e1b9c33aa`. _An agent wrote this comment._" | `mira-tools` | 07-07 14:40 | 07-07 14:40 | `claude` |
| "approve 8d2f41a0c7" | `mira-tools` | 07-08 21:15 | 07-08 21:15 | `null` |

## docs/rfc/reminders.md at commit `3c9e1f0a2b`

```markdown
# Reminders

## Problem

Members borrow tools for a week. They need to hear before a loan is due and while it
is overdue. Reminders by text message are out of scope.

- Members who are away get reminders they can't act on, and stop reading them. They
  need to pause them. Changing due dates is out of scope.

## Design

### Sending reminders

A job runs every hour. For each loan without a return date, it e-mails the borrower
two days before the due date, and on each day that the loan is overdue, at most five
times. It writes each e-mail it sends to `reminders_sent` (loan, date) and sends none
that is already there.

### Reminder language

Not built yet: #70.

A member picks English or Spanish on their account page. It is stored as `language` on
the member's row, and each reminder is sent in it. Members without one get English.

### Pausing reminders while away

Not built yet: #72.

A member sets "away until" on their account page, at most 60 days ahead. It is stored
as `paused_until` on the member's row, a date or empty. The job sends nothing to a
member while today is before `paused_until`. Reminders that fall due in the pause are
dropped: the first one after it is the next that falls due. If saving the date fails,
the page says so and nothing changes. Older versions of the job ignore the new column,
so the job and the migration can be deployed in either order.

## Decisions

- **Sending reminders:** a job, or an e-mail at the moment a loan falls due. The job,
  because one run can be repeated safely.
- **Where to store a pause:** on the member, or on each loan. On the member, because
  the member is away, not the loan.
- **Reminders due in a pause:** drop them, or send them all when it ends. Drop them,
  because a burst of old reminders is what members complained about.

## Approval

- Sending reminders: not significant, one job and one table.
- Reminder language: significant, because it stores new data about members.
- Pausing reminders: significant, because it stores new data about members.
```

## docs/rfc/reminders.md on the main branch now

`git diff --stat 3c9e1f0a2b origin/main -- docs/rfc/reminders.md` prints
`1 file changed, 16 insertions(+), 3 deletions(-)`. The file:

```markdown
# Reminders

## Problem

Members borrow tools for a week, from one of the library's two sheds. They need to
hear before a loan is due and while it is overdue. Reminders by text message are out
of scope.

- Members who are away get reminders they can't act on, and stop reading them. They
  need to pause them. Changing due dates is out of scope.
- Members bring tools back to the wrong shed. Each reminder should say which one.

## Design

### Sending reminders

A job runs every hour. For each loan without a return date, it e-mails the borrower
two days before the due date, and on each day that the loan is overdue, at most five
times. It writes each e-mail it sends to `reminders_sent` (loan, date) and sends none
that is already there.

### Reminder language

Not built yet: #70.

A member picks English or Spanish on their account page. It is stored as `language` on
the member's row, and each reminder is sent in it. Members without one get the
language of the shed that the tool belongs to.

### Pausing reminders while away

Not built yet: #72.

A member sets "away until" on their account page, at most 60 days ahead. It is stored
as `paused_until` on the member's row, a date or empty. The job sends nothing to a
member while today is before `paused_until`. Reminders that fall due in the pause are
dropped: the first one after it is the next that falls due. If saving the date fails,
the page says so and nothing changes. Older versions of the job ignore the new column,
so the job and the migration can be deployed in either order.

### Return shed in reminders

Not built yet: #75.

Each reminder names the shed that the tool belongs to, from `tools.shed`. A tool with
no shed gets "either shed".

## Decisions

- **Sending reminders:** a job, or an e-mail at the moment a loan falls due. The job,
  because one run can be repeated safely.
- **Where to store a pause:** on the member, or on each loan. On the member, because
  the member is away, not the loan.
- **Reminders due in a pause:** drop them, or send them all when it ends. Drop them,
  because a burst of old reminders is what members complained about.
- **Which shed to name:** the tool's own, or the nearest to the member. The tool's
  own, because each shed keeps its own tools.

## Approval

- Sending reminders: not significant, one job and one table.
- Reminder language: significant, because it stores new data about members.
- Pausing reminders: significant, because it stores new data about members.
- Return shed: not significant, it only adds a line to each e-mail.
```

## AGENTS.md on the main branch, in short

Run `make check` before opening a pull request. Agents merge their own pull requests
once a fresh review covers the latest commit and all checks pass. Squash when merging.
