"""The only place that asks what time it is, so a test can decide.

Times are the shop's own local time, to the minute, with no time zone: a bike
picked up at the counter comes back to the same counter.
"""

import os
from datetime import datetime

from hire.errors import HireError

FORMAT = "%Y-%m-%d %H:%M"


def now() -> datetime:
    fixed = os.environ.get("HIRE_NOW")
    return read(fixed) if fixed else datetime.now().replace(second=0, microsecond=0)


def read(text: str) -> datetime:
    try:
        return datetime.strptime(text.strip(), FORMAT)
    except ValueError:
        raise HireError(f"'{text}' isn't a time. Write it like 2026-05-03 09:00.") from None


def write(moment: datetime) -> str:
    return moment.strftime(FORMAT)
