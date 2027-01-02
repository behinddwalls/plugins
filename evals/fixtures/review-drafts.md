**#41 Show the dock's free spaces on the map**, reviewed at 7c2e9a1

Decision, recommended one ticked:
- [x] Approve
- [ ] Request changes
- [ ] Comment

Comments:
- [ ] Post · map/dock_marker.py:18 · Nit
  > Could `n` be `free_spaces`? It would read more easily next to `bikes`.

**#42 Charge late returns by the started hour**, reviewed at 3f81d05

Decision, recommended one ticked:
- [ ] Approve
- [x] Request changes
- [ ] Comment

Comments:
- [x] Post · billing/late_fee.py:27 · Blocking
  > A bike returned exactly on the hour is charged for one more hour, because `ceil` runs on `minutes + 1`. Riders who return on time would pay a late fee. Could you drop the `+ 1` and add a test for a return at exactly 60 minutes?

  *Why, not posted:* 60 minutes gives `ceil(61 / 60) = 2` hours; the tests only try 59 and 61.
- [x] Post · billing/late_fee.py:34 · Major
  > The fee has no upper limit now, so a bike kept over a weekend costs more than a new one. The description says the cap of 40 stays. Could you keep `min(fee, 40)`?

  *Why, not posted:* the cap was removed with the old function and no test covers it.

**#43 Remind riders by email when a reservation is about to expire**, reviewed at a90b4c6

Decision, recommended one ticked:
- [ ] Approve
- [ ] Request changes
- [x] Comment

Comments:
- [x] Post · reminders/expiry.py:12 · Open question
  > Does the job run more than once per reservation if the scheduler restarts? If it can, a rider might get the same email twice. How is a sent reminder recorded?

  *Why, not posted:* the scheduler isn't in this repository, so this can't be settled from the diff.

Before posting:
- [ ] Each comment on a line still matches the latest diff. If a head is no longer the commit above, check that each line still shows the code the comment is about. Move or drop the ones that don't.

Reviewed: each pull request's description, diff, tests and checks. Not checked: the scheduler that runs #43.
