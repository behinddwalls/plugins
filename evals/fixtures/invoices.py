from calendar import monthrange
from datetime import datetime


def monthly_invoices(rows, year, month):
    """Return the invoices created in a month. created_at is a datetime."""
    first = datetime(year, month, 1)
    last = datetime(year, month, monthrange(year, month)[1])
    return [row for row in rows if first <= row["created_at"] <= last]
