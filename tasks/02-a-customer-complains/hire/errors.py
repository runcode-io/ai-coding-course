class HireError(Exception):
    """Something the person at the counter can put right. The message says how."""


class NotFound(HireError):
    pass


class NotAvailable(HireError):
    pass
