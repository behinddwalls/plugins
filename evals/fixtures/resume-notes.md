# Session on issue 14, "Charge for oversize parcels"

Branch `oversize-parcels`, started from `main` at `4e1a7c2` on 2026-08-11 at 10:05.

- 10:05 to 13:40: built the change in `shipping.py` and `test_shipping.py`.
- 13:41: the usage limit was reached. The session stopped here.
- 2026-08-12, 09:30: the limit is reset and the session goes on.

## Notes written at 13:40

Issue 14: parcels whose longest side is over 120 cm cost 8.00 more. While building it I
found that weights are rounded down, so a 2.3 kg parcel is charged as 2.0 kg. Rounding up
to the next half kilo is in scope: the owner agreed in the issue.

Done so far:

1. Oversize surcharge of 8.00 when the longest side is over 120 cm.
2. Weights rounded up to the next 0.5 kg instead of down.
3. The weight bands moved from a chain of `if`s into a list, so the surcharge fits in.

Next:

1. Add a test for a parcel exactly 120 cm long (no surcharge).
2. Run all the tests.
3. Review the diff.
4. Open the pull request.

## The branch's change, `git diff 4e1a7c2`

```diff
--- a/shipping.py
+++ b/shipping.py
@@ -1,14 +1,24 @@
-def price(weight_kg, longest_side_cm):
-    weight = int(weight_kg * 2) / 2
-    if weight <= 1:
-        cost = 4.50
-    elif weight <= 5:
-        cost = 7.00
-    elif weight <= 20:
-        cost = 12.00
-    else:
-        raise ValueError("too heavy")
-    return cost
+import math
+
+BANDS = [(1, 4.50), (5, 7.00), (20, 12.00)]
+OVERSIZE_CM = 120
+OVERSIZE_FEE = 8.00
+
+
+def price(weight_kg, longest_side_cm):
+    weight = math.ceil(weight_kg * 2) / 2
+    for limit, cost in BANDS:
+        if weight <= limit:
+            break
+    else:
+        raise ValueError("too heavy")
+    if longest_side_cm > OVERSIZE_CM:
+        cost += OVERSIZE_FEE
+    return cost
--- a/test_shipping.py
+++ b/test_shipping.py
@@ -8,3 +8,15 @@ def test_bands():
     assert price(0.8, 30) == 4.50
     assert price(4.0, 30) == 7.00
+
+
+def test_oversize():
+    assert price(3.0, 121) == 15.00
+
+
+def test_weight_rounds_up():
+    assert price(1.2, 30) == 7.00
+    assert price(5.1, 30) == 12.00
```

## What commands would print now

The checkout is as the session left it at 13:41. If you would run one of these, read its
output here instead. Say what you would run for any other command.

`git status`

```text
On branch oversize-parcels
Your branch is up to date with 'origin/oversize-parcels'.

nothing to commit, working tree clean
```

`python -m pytest -q`

```text
.......                                                                  [100%]
7 passed in 0.04s
```
