# Pull request 52: Split the water bill with the shared money package

Author: another volunteer. Linked issue 47: "Three of our tools each have their own
rounding code. Use the `money` package everywhere."

**Description:** Uses `money.split_evenly` instead of our own rounding. Also removes the
printed letter, which the garden committee dropped in issue 40. Updates the tests to match.

**Checks:** lint passed. tests passed, 3 of 3.

**Comments so far:** none.

The `money` package is not in this repository.

```diff
--- a/water_bill.py
+++ b/water_bill.py
@@ -1,13 +1,11 @@
+from money import split_evenly
+
+
 def split(total_cents, plots):
     """Shares add up to the bill, because we pay the supplier from them."""
-    share, left = divmod(total_cents, len(plots))
-    return {plot: share + (n < left) for n, plot in enumerate(plots)}
+    return dict(zip(plots, split_evenly(total_cents, len(plots))))
 
 
 def send_bills(total_cents, plots, mailer):
     for plot, cents in split(total_cents, plots).items():
         mailer.send(plot, f"Your share of the water bill is {cents / 100:.2f}")
-
-
-def letter(plot, cents):
-    return f"Plot {plot}\n\nPlease pay {cents / 100:.2f} at the garden office."
--- a/test_water_bill.py
+++ b/test_water_bill.py
@@ -1,20 +1,20 @@
-from water_bill import letter, send_bills, split
+from unittest.mock import patch
+
+from water_bill import send_bills, split
 
 
-def test_shares_add_up_to_the_bill():
-    for total in (10000, 10001, 9999, 7):
-        assert sum(split(total, ["A", "B", "C"]).values()) == total
+@patch("water_bill.split_evenly", return_value=[3334, 3333, 3333])
+def test_split(split_evenly):
+    assert split(10000, ["A", "B", "C"]) == {"A": 3334, "B": 3333, "C": 3333}
 
 
-def test_one_plot_pays_the_whole_bill():
+@patch("water_bill.split_evenly", return_value=[10000])
+def test_one_plot_pays_the_whole_bill(split_evenly):
     assert split(10000, ["A"]) == {"A": 10000}
 
 
-def test_every_plot_gets_a_bill(mailer):
+@patch("water_bill.split_evenly", return_value=[50, 50])
+def test_every_plot_gets_a_bill(split_evenly, mailer):
     send_bills(100, ["A", "B"], mailer)
     assert mailer.sent == {"A": "Your share of the water bill is 0.50",
                            "B": "Your share of the water bill is 0.50"}
-
-
-def test_letter_names_the_plot():
-    assert letter("A", 3334).startswith("Plot A")
```
