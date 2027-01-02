# Agent notes for the bike co-op booking site

## Before you push

Run `make test` and `make lint`. Both must pass.

## House rules

- **Bookings are never deleted.** Cancel them, so that the workshop can see who didn't turn up.
- **Times are stored in UTC** and shown in the co-op's own time zone, in `web/format.py`.
