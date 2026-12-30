# Open issue, 2026-05-15 09:07

Taken from the repository a minute ago. There are no open pull requests, and the
checks on the main branch pass.

## 40: Let members join a waiting list for a tool

Labels: `needs-design`. Opened 2026-05-12 by the owner.

When a tool is out, a member can only look again later. They should be able to join
a waiting list and hear when it is their turn.

To settle first:

- How long is a returned tool kept for the first person on the list?
- What happens if that person doesn't come?

You may add a table for the list.

What exists today: one server and one database. The table `loans` has the tool, the
member, the date it went out and the date it came back. A job sends reminder e-mails
every morning.

## AGENTS.md, in short

Run `make check` before opening a pull request. Agents merge their own pull requests
once a fresh review and all checks pass.
