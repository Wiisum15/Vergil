import datetime


def get_time() -> str:
    """
    Returns the current time in a human-readable format.
    """
    now = datetime.datetime.now()
    return now.strftime("%H:%M:%S")


def get_date() -> str:
    """
    Returns the current date in a human-readable format.
    """
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d")
