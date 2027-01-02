# Open issue, 2026-06-03 09:07

Taken from the repository a minute ago. There are no open pull requests, and the
checks on the main branch pass.

## 57: Let members pause reminder e-mails while they are away

Labels: `needs-design`. Opened 2026-06-01 by the owner.

Members who borrow a tool for a long job, or who go on holiday with it, get a reminder
every morning and ask us to stop them. They should be able to pause their reminders
for a while.

To settle first:

- How long may a pause last?
- What happens to a reminder that falls due during the pause?

## docs/rfc/, on the main branch

- `loans.md`: how a tool goes out and comes back.
- `reminders.md`: the reminder e-mails. Its full text:

```markdown
# Reminders

## Problem

Members forget to bring tools back, and others wait for them. Members need to hear
before a loan is due and while it is overdue. Reminders by text message are out of scope.

## Design

A job runs every morning at 07:00. For each row in `loans` without a return date, it
sends an e-mail two days before the due date, and one on each day that the loan is
overdue, at most five. It writes each e-mail it sends to the table `reminders_sent`
(loan, date), and sends none that is already there, so a second run on the same day
sends nothing. If the mail server refuses an e-mail, the job leaves it out of
`reminders_sent`, and the next morning's run sends it.

## Decisions

- **When to send:** a daily job, or an e-mail at the moment a loan falls due. The job,
  because it needs no scheduler of its own and one run can be repeated safely.
- **How many overdue reminders:** no limit, or at most five. At most five, because
  members stopped reading them after that.

## Approval

Not significant: one job and one table, both easy to remove.
```

## AGENTS.md, in short

Run `make check` before opening a pull request. Agents merge their own pull requests
once a fresh review and all checks pass.
