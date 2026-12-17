"""The bikes the shop owns, from data/bikes.csv."""

import csv
from dataclasses import dataclass

from hire import store
from hire.errors import NotFound


@dataclass(frozen=True)
class Bike:
    code: str
    kind: str
    name: str
    in_repair: bool


def all_bikes() -> list[Bike]:
    with open(store.folder() / "bikes.csv", newline="", encoding="utf-8") as file:
        return [
            Bike(row["code"], row["kind"], row["name"], row["in_repair"] == "yes")
            for row in csv.DictReader(file)
        ]


def find(code: str) -> Bike:
    for bike in all_bikes():
        if bike.code == code.strip().upper():
            return bike
    raise NotFound(f"There is no bike {code}. 'python3 -m hire bikes' lists them.")
