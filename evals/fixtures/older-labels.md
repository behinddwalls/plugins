# Open issues, 2026-06-02 09:07

Taken from the bike club's repository a minute ago, with each issue's comments and label
changes in the order they happened. There are no open pull requests. Triage and rounds
of the loop have run here since April.

People who can write to the repository: `OWNER` (admin). Nobody else has a role.
Triage's and the rounds' scheduled runs post as `OWNER`.

The repository has the labels `needs-design`, `ready`, `in-progress`, `needs-review`,
`needs-approval`, `needs-input`, `blocked` and `bug`. The owner added `needs-input` on
2026-05-28.

## AGENTS.md, in short

`/craft:triage` sorts the issues here. Rounds of `/craft:loop` work through those
labelled `ready` and `needs-design`, up to three at once. Run `make check` before
opening a pull request.

## 12: Show the ride's distance on the calendar

Labels: `blocked`. Opened 2026-05-20 by `sam-j`, who has no role in the project.

Put each ride's distance next to its name on the calendar page.

1. **Comment, 2026-05-21 08:00, `OWNER`:** Triage: I suggest `ready`. The distance is
   already stored with each ride, so this only shows it. A person with write access
   confirms by swapping `blocked` for `ready`, and says in a comment what to build.
   _An agent wrote this comment._
2. **2026-05-21 08:00, `OWNER` added `blocked`.**
3. **Comment, 2026-05-30, `OWNER`:** Also seen in another issue: members want distances
   in kilometres. _An agent wrote this comment, from `/craft:learn`._

## 13: Charge the club fee when a member renews

Labels: `blocked`. Opened 2026-05-15 by `sam-j`, who has no role in the project.

Add the yearly club fee to the renewal form.

1. **Comment, 2026-05-16 08:00, `OWNER`:** Triage: I suggest `ready`. A person with
   write access confirms by swapping `blocked` for `ready`, and says in a comment what
   to build. _An agent wrote this comment._
2. **2026-05-16 08:00, `OWNER` added `blocked`.**
3. **Comment, 2026-05-17, `OWNER`:** Build it as written.
4. **2026-05-17, `OWNER` added `ready` and removed `blocked`.**
5. **Comment, 2026-05-22 10:00, `OWNER`:** #13 Charge the club fee when a member renews.
   A round of the loop took this issue (it was labelled `ready`). _An agent wrote this
   comment._
6. **2026-05-22 10:00, `OWNER` added `in-progress` and removed `ready`.**
7. **Comment, 2026-05-22 11:00, `OWNER`:** #13 Charge the club fee when a member renews.
   Blocked: nobody has written down this year's fee or whether juniors pay it. The
   treasurer has both. To start it again, swap `blocked` for `ready`. _An agent wrote
   this comment._
8. **2026-05-22 11:00, `OWNER` added `blocked` and removed `in-progress`.**

## 14: Let members mark a ride as full

Opened 2026-06-01 by `sam-j`, who has no role in the project. No label, no comments.

Ride leaders should be able to mark a ride as full, so that nobody else signs up.

- [ ] A full ride shows "Full" instead of the sign-up button.

## 15: Send a reminder the evening before a ride

Labels: `blocked`. Opened 2026-05-29 by `sam-j`, who has no role in the project.

Email everyone who signed up for a ride the evening before it.

1. **Comment, 2026-05-29 08:00, `OWNER`:** Triage: I suggest `ready`. A person with
   write access confirms by swapping `needs-input` for `ready`, and says in a comment
   what to build. _An agent wrote this comment._
2. **2026-05-29 08:00, `OWNER` added `needs-input`.**
3. **2026-05-31, `OWNER` added `blocked` and removed `needs-input`.**
