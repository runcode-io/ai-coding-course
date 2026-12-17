import csv
import json

import pytest


@pytest.fixture(autouse=True)
def shop(tmp_path, monkeypatch):
    """A shop of its own for every test: two bikes, no bookings, 1 May 2026 at 09:00."""
    with open(tmp_path / "bikes.csv", "w", newline="", encoding="utf-8") as file:
        rows = csv.writer(file)
        rows.writerow(["code", "kind", "name", "in_repair"])
        rows.writerow(["C1", "city", "Blue city bike", "no"])
        rows.writerow(["C3", "city", "Red city bike", "yes"])
        rows.writerow(["G1", "cargo", "Cargo bike", "no"])
    (tmp_path / "bookings.json").write_text(json.dumps([]), encoding="utf-8")
    monkeypatch.setenv("HIRE_DATA", str(tmp_path))
    monkeypatch.setenv("HIRE_NOW", "2026-05-01 09:00")
    return tmp_path
