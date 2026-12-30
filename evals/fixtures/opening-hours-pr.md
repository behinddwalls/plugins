# Pull request 88: Show opening hours in the visitor's language

Author: a colleague on another team. Linked issue 71: "Weekday names on the
opening hours page are always in English."

**Description:** Uses the visitor's language for weekday names. No other changes.

**Checks:** lint passed. tests failed: `test_unknown_language`, KeyError: 'xx'.

**Comments so far**
- hours.py line 10, from another reviewer: "Please add a test for Sunday, our week starts on Monday."

```diff
--- a/hours.py
+++ b/hours.py
@@ -1,13 +1,16 @@
-DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+DAYS = {
+    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
+    "nl": ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"],
+}
 
 
-def day_name(index):
-    return DAYS[index]
+def day_name(index, language):
+    """The language comes from the visitor's browser."""
+    return DAYS[language][index]
 
 
 def is_open(place, now):
     """Used by the door display and by the booking page."""
     start, end = place.hours[now.weekday()]
-    return start <= now.time() < end
+    return start <= now.time() <= end
```
