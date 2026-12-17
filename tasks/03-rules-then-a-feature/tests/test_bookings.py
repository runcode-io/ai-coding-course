from datetime import datetime

import pytest

from hire import bookings, report, store
from hire.errors import HireError, NotAvailable, NotFound


def day(number, hour=9):
    return datetime(2026, 5, number, hour)


def test_booking_is_kept():
    made = bookings.book("c1", " Ines ", day(4), day(6))
    assert (made.number, made.bike, made.customer, made.paid) == (1001, "C1", "Ines", 2400)
    assert store.load() == [made]


def test_one_bike_for_one_customer_at_a_time():
    bookings.book("C1", "Ines", day(4), day(6))
    with pytest.raises(NotAvailable):
        bookings.book("C1", "Tom", day(5), day(7))
    bookings.book("C1", "Tom", day(6), day(7))


def test_a_bike_in_repair_stays_in():
    with pytest.raises(NotAvailable):
        bookings.book("C3", "Ines", day(4), day(6))
    with pytest.raises(NotFound):
        bookings.book("X9", "Ines", day(4), day(6))


def test_extending():
    made = bookings.book("C1", "Ines", day(4), day(6))
    assert bookings.extend(made.number, day(7)) == 1200
    assert store.load()[0].paid == 3600
    with pytest.raises(HireError):
        bookings.extend(made.number, day(5))


def test_extending_into_the_next_booking():
    made = bookings.book("C1", "Ines", day(4), day(6))
    bookings.book("C1", "Tom", day(7), day(8))
    with pytest.raises(NotAvailable):
        bookings.extend(made.number, day(9))


def test_bringing_it_back(monkeypatch):
    made = bookings.book("C1", "Ines", day(4), day(6))
    monkeypatch.setenv("HIRE_NOW", "2026-05-06 11:00")
    assert bookings.bring_back(made.number) == 1700
    with pytest.raises(HireError):
        bookings.bring_back(made.number)


def test_cancelling_frees_the_bike():
    made = bookings.book("C1", "Ines", day(4), day(6))
    assert bookings.cancel(made.number) == 2400
    bookings.book("C1", "Tom", day(4), day(6))


def test_takings():
    bookings.book("C1", "Ines", day(4), day(6))
    bookings.book("G1", "Tom", day(4), day(5))
    assert report.takings("2026-05") == {"cargo": 3500, "city": 2400}
    assert report.takings("2026-06") == {}
