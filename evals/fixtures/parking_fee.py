HOUR = 60
DAY = 24 * HOUR
RATE = 3
DAY_LIMIT = 20


def parking_fee(minutes):
    """Used by the exit barrier and by the monthly invoice.

    The first 15 minutes are free. After that, each started hour costs 3,
    up to 20 for each 24 hours.
    """
    if minutes < 0:
        raise ValueError("minutes cannot be negative")
    if minutes <= 15:
        return 0
    days, rest = divmod(minutes, DAY)
    hours = rest // HOUR + 1
    return days * DAY_LIMIT + min(hours * RATE, DAY_LIMIT)
