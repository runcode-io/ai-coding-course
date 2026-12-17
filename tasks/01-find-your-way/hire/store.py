"""Reading and writing data/bookings.json. Nothing else touches the file."""

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from hire import clock


@dataclass
class Booking:
    number: int
    bike: str
    customer: str
    start: datetime
    end: datetime
    paid: int  # pence, all the money taken for it so far
    returned: datetime | None = None
    cancelled: bool = False


def folder() -> Path:
    """Where the data is: HIRE_DATA, else the data folder beside the program."""
    return Path(os.environ.get("HIRE_DATA") or Path(__file__).parent.parent / "data")


def load() -> list[Booking]:
    rows = json.loads((folder() / "bookings.json").read_text(encoding="utf-8"))
    return [Booking(**{**row, **_times(row, clock.read)}) for row in rows]


def save(bookings: list[Booking]) -> None:
    rows = [asdict(b) for b in bookings]
    rows = [{**row, **_times(row, clock.write)} for row in rows]
    # Written beside the old file and then swapped in, so a crash loses nothing.
    new = folder() / "bookings.json.new"
    new.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    new.replace(folder() / "bookings.json")


def _times(row: dict, change) -> dict:
    return {key: change(row[key]) for key in ("start", "end", "returned") if row[key]}
