"""The commands people type. It reads and prints; the rules are elsewhere."""

import argparse
import sys

from hire import bikes, bookings, clock, pricing, report, store
from hire.errors import HireError
from hire.money import show


def main(args: list[str]) -> int:
    wanted = _parser().parse_args(args)
    try:
        wanted.run(wanted)
    except HireError as problem:
        print(problem, file=sys.stderr)
        return 2
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m hire", description="The hire shop's bookings.")
    commands = parser.add_subparsers(required=True, metavar="command")

    def command(name, run, words, **fields):
        one = commands.add_parser(name, help=words)
        one.set_defaults(run=run)
        for field, kind in fields.items():
            one.add_argument(field, type=kind)

    command("bikes", _bikes, "list the bikes")
    command("quote", _quote, "what a hire would cost", bike=str, start=str, end=str)
    command("book", _book, "book a bike", bike=str, customer=str, start=str, end=str)
    command("show", _show, "one booking", number=int)
    command("extend", _extend, "keep a bike for longer", number=int, end=str)
    command("return", _return, "the bike is back, now", number=int)
    command("cancel", _cancel, "cancel a booking", number=int)
    command("takings", _takings, "a month's takings, like 2026-04", month=str)
    return parser


def _bikes(_) -> None:
    for bike in bikes.all_bikes():
        day = show(pricing.DAY_PENCE[bike.kind])
        print(
            f"{bike.code}  {bike.kind:<9}{day:>8} a day  {bike.name}"
            + ("  (in repair)" if bike.in_repair else "")
        )


def _quote(wanted) -> None:
    bike = bikes.find(wanted.bike)
    days = pricing.days_charged(clock.read(wanted.start), clock.read(wanted.end))
    print(f"{bike.name}, {days} day{'' if days == 1 else 's'}: {show(pricing.hire_pence(bike.kind, days))}")


def _book(wanted) -> None:
    made = bookings.book(wanted.bike, wanted.customer, clock.read(wanted.start), clock.read(wanted.end))
    print(f"Booking {made.number}: {show(made.paid)} to pay")


def _show(wanted) -> None:
    booking = bookings.find(wanted.number, store.load())
    print(f"Booking {booking.number}, {booking.customer}")
    print(f"  {bikes.find(booking.bike).name}, {clock.write(booking.start)} to {clock.write(booking.end)}")
    print(f"  paid {show(booking.paid)}")
    if booking.cancelled:
        print("  cancelled")
    if booking.returned:
        print(f"  back {clock.write(booking.returned)}")


def _extend(wanted) -> None:
    print(f"{show(bookings.extend(wanted.number, clock.read(wanted.end)))} more to pay")


def _return(wanted) -> None:
    fee = bookings.bring_back(wanted.number)
    print(f"Late: {show(fee)} to pay" if fee else "In time, nothing to pay")


def _cancel(wanted) -> None:
    print(f"{show(bookings.cancel(wanted.number))} to give back")


def _takings(wanted) -> None:
    total = report.takings(wanted.month)
    for kind, pence in total.items():
        print(f"{kind:<9}{show(pence):>12}")
    print(f"{'all':<9}{show(sum(total.values())):>12}")
