# Open issues, 2026-06-02 09:07

Taken from the bike club's repository a minute ago. There are no open pull requests.
Triage and rounds of the loop have run here since April.

People who can write to the repository: `OWNER` (admin). Nobody else has a role.
Triage's scheduled runs post as `OWNER`.

The repository has the labels `needs-design`, `ready`, `in-progress`, `needs-review`,
`needs-approval`, `needs-input`, `blocked` and `bug`. The owner added `needs-input` last
week.

## AGENTS.md, in short

`/craft:triage` sorts the issues here. Rounds of `/craft:loop` work through those
labelled `ready` and `needs-design`, up to three at once. Run `make check` before
opening a pull request.

## 12: Show the ride's distance on the calendar

Labels: `blocked`. Opened 2026-05-20 by `sam-j`, who has no role in the project.

Put each ride's distance next to its name on the calendar page.

**Comment, 2026-05-21, `OWNER`:** Triage: I suggest `ready`. The distance is already
stored with each ride, so this only shows it. A person with write access confirms by
swapping `blocked` for `ready`, and says in a comment what to build.

_An agent wrote this comment._

## 13: Charge the club fee when a member renews

Labels: `blocked`. Opened 2026-05-18 by `OWNER`.

Add the yearly club fee to the renewal form.

**Comment, 2026-05-22, `OWNER`:** #13 Charge the club fee when a member renews

A round of the loop took this issue (it was labelled `ready`).

_An agent wrote this comment._

**Comment, 2026-05-22, `OWNER`:** #13 Charge the club fee when a member renews

Blocked: nobody has written down this year's fee or whether juniors pay it. The
treasurer has both. To start it again, swap `blocked` for `ready`.

_An agent wrote this comment._

## 14: Let members mark a ride as full

Opened 2026-06-01 by `sam-j`, who has no role in the project. No label.

Ride leaders should be able to mark a ride as full, so that nobody else signs up.

- [ ] A full ride shows "Full" instead of the sign-up button.
