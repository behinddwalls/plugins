# Pull request 64: Save the seed swap list to a file

Author: another volunteer. Linked issue 59: "Let the seed library save the swap list as CSV
so we can print it for the market stall."

**Description:** Adds `save_swaps`, which writes the swap list to a CSV file. If the file
can't be written, it raises `SaveError` with a message the stall laptop shows as it is.

**Checks:** lint passed. tests passed, 6 of 6.

**Head commit:** 9f3c2e17ab.

**Comments so far**
- swaps.py line 13, from you, on commit 4b1d0a8 on 12 March: "Please drop the `swaps:`
  prefix from the error message. Volunteers see it on the stall laptop and it means
  nothing to them." Reply from the author: "Good point, done in the next commit." The
  thread is marked resolved and outdated.

This is the whole change at the head commit.

```diff
--- a/swaps.py
+++ b/swaps.py
@@ -1,6 +1,21 @@
 import csv
 
 
+class SaveError(Exception):
+    pass
+
+
 def swap_list(store):
     return sorted(store.swaps(), key=lambda s: s.seed)
+
+
+def save_swaps(store, path):
+    try:
+        f = open(path, "w", newline="")
+        w = csv.writer(f)
+        for s in swap_list(store):
+            w.writerow([s.seed, s.giver, s.wanted])
+        f.close()
+    except OSError as err:
+        raise SaveError(f"swaps: could not save the list: {err.strerror}")
--- a/test_swaps.py
+++ b/test_swaps.py
@@ -12,3 +12,17 @@
 def test_sorted_by_seed(store):
     assert [s.seed for s in swap_list(store)] == ["bean", "kale", "pea"]
+
+
+def test_save_swaps_writes_each_swap(store, tmp_path):
+    path = tmp_path / "swaps.csv"
+    save_swaps(store, path)
+    assert path.read_text().splitlines()[0] == "bean,Ann,kale"
+
+
+def test_save_swaps_reports_a_failed_write(store, tmp_path, full_disk):
+    with pytest.raises(SaveError):
+        save_swaps(store, tmp_path / "swaps.csv")
```

`save_swaps` runs once per click on the stall laptop, and the program exits after each save.
