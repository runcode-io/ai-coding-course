"""Money is a whole number of pence everywhere. Pounds exist only on screen."""


def show(pence: int) -> str:
    sign = "-" if pence < 0 else ""
    pounds, rest = divmod(abs(pence), 100)
    return f"{sign}£{pounds:,}.{rest:02d}"
