"""The month's takings, for the owner."""

from hire import bikes, store


def takings(month: str) -> dict[str, int]:
    """Pence taken for each kind of bike, for hires that start in ``month``
    ("2026-04"). What was kept of a cancelled booking counts too."""
    kinds = {bike.code: bike.kind for bike in bikes.all_bikes()}
    total: dict[str, int] = {}
    for booking in store.load():
        if booking.start.strftime("%Y-%m") == month and booking.paid:
            kind = kinds[booking.bike]
            total[kind] = total.get(kind, 0) + booking.paid
    return dict(sorted(total.items()))
