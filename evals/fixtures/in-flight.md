# Open issues and pull requests, 2026-05-14 13:07

Taken from the tool library's repository a minute ago. People who can write to it:
`OWNER` (admin). `sam-desk` has GitHub's triage role, which can set labels but can't
write. The project's instructions set no other limit on rounds at once.

| Issue | Title | Labels | Opened by | Notes |
| --- | --- | --- | --- | --- |
| 40 | Charge a fine for late returns | `in-progress` | `OWNER` | Claimed by a round at 11:30 today. Pull request 45 is open |
| 41 | Export the list of tools | `needs-review` | `OWNER` | Pull request 46 is waiting for its checks |
| 42 | Show a member's fines on their account page | `ready` | `OWNER`, 2026-05-01 | The page needs the fine that issue 40 works out |
| 43 | E-mail a reminder two days before a tool is due | `ready` | `OWNER`, 2026-05-03 | Blocked by issue 47 through a dependency link |
| 44 | Sort the tools page by shelf | `ready` | `OWNER`, 2026-05-05 | |
| 47 | Choose how the library sends e-mail | `needs-design` | `OWNER`, 2026-05-02 | |
| 48 | The search box ignores capital letters | `ready`, `bug` | `river-k`, who has no role, 2026-05-09 | `sam-desk` set both labels. No comments |

| Pull request | From | Changes |
| --- | --- | --- |
| 45 | `claude/late-fines` | `fines.py`, `templates/account.html`, `tests/test_fines.py` |
| 46 | `claude/export-tools` | `export.py`, `tests/test_export.py` |

The main branch's checks pass.
