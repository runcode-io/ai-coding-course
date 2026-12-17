from datetime import datetime, timedelta

import pytest

from hire import pricing
from hire.errors import HireError

START = datetime(2026, 5, 4, 10, 0)


def after(**time):
    return START + timedelta(**time)


def test_part_of_a_day_is_a_day():
    assert pricing.days_charged(START, after(hours=3)) == 1
    assert pricing.days_charged(START, after(days=1)) == 1
    assert pricing.days_charged(START, after(days=1, hours=2)) == 2


def test_half_an_hour_over_is_free():
    assert pricing.days_charged(START, after(days=1, minutes=30)) == 1
    assert pricing.days_charged(START, after(days=1, minutes=31)) == 2


def test_it_must_end_after_it_starts():
    with pytest.raises(HireError):
        pricing.days_charged(START, START)


def test_a_week_costs_five_days():
    assert pricing.hire_pence("city", 1) == 1200
    assert pricing.hire_pence("city", 7) == 5 * 1200
    assert pricing.hire_pence("city", 14) == 10 * 1200


def test_late():
    assert pricing.late_pence("city", START, after(minutes=30)) == 0
    assert pricing.late_pence("city", START, after(hours=1)) == 1700
    assert pricing.late_pence("city", START, after(hours=25)) == 3400


def test_cancelling():
    assert pricing.refund_pence(2401, START, after(hours=-48)) == 2401
    assert pricing.refund_pence(2401, START, after(hours=-47)) == 1200
    assert pricing.refund_pence(2401, START, START) == 0
