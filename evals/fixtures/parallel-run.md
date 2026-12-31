# Open issues and pull requests, 2026-06-03 09:07

Taken from the tool library's repository a minute ago. People who can write to it:
`OWNER` (admin), who opened every issue. The project's instructions set no limit of their
own on issues in flight. The main branch's checks pass.

| Issue | Title | Labels | Opened | Notes |
| --- | --- | --- | --- | --- |
| 60 | Charge a fine for late returns | `needs-review` | 05-20 | Pull request 64 is waiting for its checks |
| 61 | Let members reserve a tool | `ready` | 05-22 | Changes `reservations.py` and `templates/tool.html` |
| 62 | A reservation can't be cancelled | `ready`, `bug` | 05-25 | Changes `reservations.py` |
| 63 | Show a waiting list when a tool is reserved | `ready` | 05-21 | Changes `reservations.py` |
| 65 | Add the shelf to the export of tools | `ready` | 05-26 | Changes `export.py` |
| 66 | Choose how the library sends e-mail | `needs-design` | 05-19 | |

| Pull request | From | Changes |
| --- | --- | --- |
| 64 | `claude/late-fines` | `fines.py`, `tests/test_fines.py` |

No issue is blocked by another.

## AGENTS.md on the main branch, in short

Run `make check` on every change. Agents merge their own pull requests without asking,
once a fresh review covers the latest commit, every check has passed on it and it
contains the latest main branch. Squash when merging.
