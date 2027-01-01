# tidecast: a tour of the repository and its design notes

Shows tide times for small harbours, from a table that the harbour office uploads each month.

## Files

```
tidecast/
├── justfile
├── README.md
├── .github/workflows/ci.yml
├── app/
│   ├── tables.py        # reads the uploaded table
│   ├── times.py         # turns table rows into tide times
│   ├── views.py         # pages for each harbour
│   └── test_times.py
└── uploads/             # the monthly tables, never edited by hand
```

## justfile

```just
test:
    python -m pytest app -q
check: test
    ruff check app
```

## .github/workflows/ci.yml

```yaml
on: [pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements.txt just
      - run: just check
```

## README.md

```markdown
# tidecast
Tide times for small harbours. Run `just check` before you push.
```

## app/times.py

```python
from datetime import timezone

def high_tides(rows):
    # Rows are in UTC. Only views.py converts to the harbour's own time.
    return [row.time.replace(tzinfo=timezone.utc) for row in rows if row.kind == "high"]
```

## app/views.py

```python
def harbour_page(harbour, tides):
    local = [t.astimezone(harbour.zone) for t in tides]
    return render("harbour.html", harbour=harbour, tides=local)
```


## doc/design.md

```markdown
# How tidecast works

tidecast has two parts.

**The importer** (`app/tables.py`) reads the table that the harbour office uploads each
month. A table that doesn't parse is rejected whole, and the importer names the file and
the line.

**The site** (`app/views.py`) shows the next tides for each harbour in its own time zone.
Pages are rendered on the server and work without JavaScript.

Both parts were written for the harbour office and the skippers who sail from it.
```
