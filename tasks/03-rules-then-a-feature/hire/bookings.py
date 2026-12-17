"""Making, changing and ending bookings."""

from datetime import datetime

from hire import bikes, clock, pricing, store
from hire.errors import HireError, NotAvailable, NotFound
from hire.store import Booking


def find(number: int, among: list[Booking]) -> Booking:
    for booking in among:
        if booking.number == number:
            return booking
    raise NotFound(f"There is no booking {number}.")


def clashes(a_start: datetime, a_end: datetime, b: Booking) -> bool:
    """Whether a hire would overlap booking b. One may start the minute another ends."""
    if b.cancelled:
        return False
    return a_start < (b.returned or b.end) and b.start < a_end


def check_free(bike: str, start: datetime, end: datetime, among: list[Booking]) -> None:
    for other in among:
        if other.bike == bike and clashes(start, end, other):
            raise NotAvailable(
                f"{bike} is booked from {clock.write(other.start)} to {clock.write(other.end)}."
            )


def book(code: str, customer: str, start: datetime, end: datetime) -> Booking:
    bike = bikes.find(code)
    if bike.in_repair:
        raise NotAvailable(f"{bike.name} is being repaired. Choose another bike.")
    if not customer.strip():
        raise HireError("Write the customer's name.")
    price = pricing.hire_pence(bike.kind, pricing.days_charged(start, end))
    everything = store.load()
    check_free(bike.code, start, end, everything)
    number = max((b.number for b in everything), default=1000) + 1
    booking = Booking(number, bike.code, customer.strip(), start, end, paid=price)
    store.save([*everything, booking])
    return booking


def extend(number: int, new_end: datetime) -> int:
    """Keep the bike for longer. Returns what is left to pay for it."""
    everything = store.load()
    booking = _open(find(number, everything))
    if new_end <= booking.end:
        raise HireError(f"It already runs until {clock.write(booking.end)}.")
    others = [b for b in everything if b.number != number]
    check_free(booking.bike, booking.end, new_end, others)
    kind = bikes.find(booking.bike).kind
    whole = pricing.hire_pence(kind, pricing.days_charged(booking.start, new_end))
    extra = whole - booking.paid
    booking.end = new_end
    booking.paid = whole
    store.save(everything)
    return extra


def bring_back(number: int) -> int:
    """The bike is back, now. Returns the late fee, 0 when it is in time."""
    everything = store.load()
    booking = _open(find(number, everything))
    booking.returned = clock.now()
    fee = pricing.late_pence(bikes.find(booking.bike).kind, booking.end, booking.returned)
    booking.paid += fee
    store.save(everything)
    return fee


def cancel(number: int) -> int:
    """Returns what the customer gets back."""
    everything = store.load()
    booking = _open(find(number, everything))
    refund = pricing.refund_pence(booking.paid, booking.start, clock.now())
    booking.cancelled = True
    booking.paid -= refund
    store.save(everything)
    return refund


def _open(booking: Booking) -> Booking:
    if booking.cancelled:
        raise HireError(f"Booking {booking.number} was cancelled.")
    if booking.returned:
        raise HireError(f"Booking {booking.number} is finished: the bike is back.")
    return booking
