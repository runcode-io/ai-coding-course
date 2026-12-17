"""What a hire costs. The rules, in words, are in docs/prices.md."""

from datetime import datetime, timedelta

from hire.errors import HireError

DAY_PENCE = {"child": 600, "city": 1200, "electric": 2800, "cargo": 3500}

DAY = timedelta(days=1)
GRACE = timedelta(minutes=30)

LATE_PENCE = 500  # for each day late, on top of the day itself


def days_charged(start: datetime, end: datetime) -> int:
    """Days of 24 hours from the pick-up. A part of a day counts as one, after
    the half hour of grace."""
    if end <= start:
        raise HireError("A hire ends after it starts. Check the two times.")
    whole, rest = divmod(end - start, DAY)
    return max(1, whole + (1 if rest > GRACE else 0))


def hire_pence(kind: str, days: int) -> int:
    """The price of a whole hire. Seven days cost as much as five, and a few days
    more never cost more than another week."""
    weeks, rest = divmod(days, 7)
    return DAY_PENCE[kind] * (weeks * 5 + min(rest, 5))


def late_pence(kind: str, due: datetime, returned: datetime) -> int:
    """The fee for bringing a bike back after its time."""
    if returned - due <= GRACE:
        return 0
    return days_charged(due, returned) * (DAY_PENCE[kind] + LATE_PENCE)


def refund_pence(paid: int, start: datetime, cancelled: datetime) -> int:
    """What a customer who cancels gets back: everything up to 48 hours before
    the pick-up, and half after that until the pick-up itself."""
    notice = start - cancelled
    if notice >= timedelta(hours=48):
        return paid
    if notice > timedelta(0):
        return paid // 2
    return 0
