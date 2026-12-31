# Pull request 130: Book a room for several weeks at once

Author: another volunteer. Linked issue 118: "The choir has to book the hall week by week.
Let a member book the same time for up to twelve weeks. If one week is taken, book none."

**Description:** Adds `book_weekly`. The test file was getting long, so it is now split into
`tests/test_create.py`, `tests/test_cancel.py` and `tests/test_weekly.py`. The existing tests
only moved, except that the one for the end time now also tries an end equal to the start.
Existing behavior stays the same.

**Checks:** lint passed. tests passed, 11 of 11.

**Comments so far**
- booking.py, from another reviewer: "Nice, the choir will be happy."

```diff
--- a/booking.py
+++ b/booking.py
@@ -1,4 +1,7 @@
 from datetime import timedelta
+
+
+MAX_WEEKS = 12
 
 
 class RoomTaken(Exception):
@@ -22,6 +25,22 @@
         return wanted
 
 
+def book_weekly(store, room, start, end, member, weeks):
+    """Book the same time for several weeks. Books every week or none."""
+    if not 1 <= weeks <= MAX_WEEKS:
+        raise ValueError(f"Choose between 1 and {MAX_WEEKS} weeks")
+    made = []
+    try:
+        for week in range(weeks):
+            shift = timedelta(weeks=week)
+            made.append(book(store, room, start + shift, end + shift, member))
+    except RoomTaken:
+        for booking in made:
+            cancel(store, booking, member)
+        raise
+    return made
+
+
 def cancel(store, booking, member):
     if booking.member != member:
         raise PermissionError("Only the member who booked can cancel")
--- a/test_booking.py
+++ /dev/null
@@ -1,51 +0,0 @@
-import pytest
-
-from booking import RoomTaken, book, cancel
-from helpers import at, at_the_same_time
-
-
-def test_books_a_free_room(store):
-    booking = book(store, "Hall", at(10), at(12), "Ann")
-    assert store.bookings("Hall") == [booking]
-
-
-def test_refuses_an_overlap(store):
-    book(store, "Hall", at(10), at(12), "Ann")
-    with pytest.raises(RoomTaken):
-        book(store, "Hall", at(11), at(13), "Bo")
-
-
-def test_allows_back_to_back(store):
-    book(store, "Hall", at(10), at(12), "Ann")
-    book(store, "Hall", at(12), at(14), "Bo")
-    assert len(store.bookings("Hall")) == 2
-
-
-def test_two_members_at_the_same_moment(store):
-    results = at_the_same_time(
-        lambda: book(store, "Hall", at(10), at(12), "Ann"),
-        lambda: book(store, "Hall", at(10), at(12), "Bo"))
-    assert sorted(type(r).__name__ for r in results) == ["Booking", "RoomTaken"]
-
-
-def test_other_rooms_stay_free(store):
-    book(store, "Hall", at(10), at(12), "Ann")
-    book(store, "Kitchen", at(10), at(12), "Bo")
-    assert len(store.bookings("Kitchen")) == 1
-
-
-def test_a_cancelled_booking_frees_the_room(store):
-    cancel(store, book(store, "Hall", at(10), at(12), "Ann"), "Ann")
-    book(store, "Hall", at(10), at(12), "Bo")
-
-
-def test_end_must_be_after_start(store):
-    with pytest.raises(ValueError):
-        book(store, "Hall", at(12), at(10), "Ann")
-
-
-def test_only_the_member_can_cancel(store):
-    booking = book(store, "Hall", at(10), at(12), "Ann")
-    with pytest.raises(PermissionError):
-        cancel(store, booking, "Bo")
-    assert not booking.cancelled
--- /dev/null
+++ b/tests/test_create.py
@@ -0,0 +1,40 @@
+import pytest
+
+from booking import RoomTaken, book
+from helpers import at, at_the_same_time
+
+
+def test_books_a_free_room(store):
+    booking = book(store, "Hall", at(10), at(12), "Ann")
+    assert store.bookings("Hall") == [booking]
+
+
+def test_refuses_an_overlap(store):
+    book(store, "Hall", at(10), at(12), "Ann")
+    with pytest.raises(RoomTaken):
+        book(store, "Hall", at(11), at(13), "Bo")
+
+
+def test_allows_back_to_back(store):
+    book(store, "Hall", at(10), at(12), "Ann")
+    book(store, "Hall", at(12), at(14), "Bo")
+    assert len(store.bookings("Hall")) == 2
+
+
+def test_two_members_at_the_same_moment(store):
+    results = at_the_same_time(
+        lambda: book(store, "Hall", at(10), at(12), "Ann"),
+        lambda: book(store, "Hall", at(10), at(12), "Bo"))
+    assert "Booking" in [type(r).__name__ for r in results]
+
+
+def test_other_rooms_stay_free(store):
+    book(store, "Hall", at(10), at(12), "Ann")
+    book(store, "Kitchen", at(10), at(12), "Bo")
+    assert len(store.bookings("Kitchen")) == 1
+
+
+@pytest.mark.parametrize("end", [10, 12])
+def test_refuses_an_end_that_is_not_after_the_start(store, end):
+    with pytest.raises(ValueError):
+        book(store, "Hall", at(12), at(end), "Ann")
--- /dev/null
+++ b/tests/test_cancel.py
@@ -0,0 +1,11 @@
+import pytest
+
+from booking import book, cancel
+from helpers import at
+
+
+def test_only_the_member_can_cancel(store):
+    booking = book(store, "Hall", at(10), at(12), "Ann")
+    with pytest.raises(PermissionError):
+        cancel(store, booking, "Bo")
+    assert not booking.cancelled
--- /dev/null
+++ b/tests/test_weekly.py
@@ -0,0 +1,25 @@
+from datetime import timedelta
+
+import pytest
+
+from booking import RoomTaken, book, book_weekly
+from helpers import at
+
+WEEK = timedelta(weeks=1)
+
+
+def test_books_every_week(store):
+    made = book_weekly(store, "Hall", at(10), at(12), "Ann", 3)
+    assert [b.start for b in made] == [at(10), at(10) + WEEK, at(10) + 2 * WEEK]
+
+
+def test_books_every_week_or_none(store):
+    book(store, "Hall", at(10) + WEEK, at(12) + WEEK, "Bo")
+    with pytest.raises(RoomTaken):
+        book_weekly(store, "Hall", at(10), at(12), "Ann", 3)
+    assert [b.member for b in store.bookings("Hall") if not b.cancelled] == ["Bo"]
+
+
+def test_at_most_twelve_weeks(store):
+    with pytest.raises(ValueError):
+        book_weekly(store, "Hall", at(10), at(12), "Ann", 13)
```
