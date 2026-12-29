import datetime as dt


def valid_date(d: str) -> bool:
    """Check if a string is a valid date

    Parameters
    ----------
    d : str
        String date to test

    Returns
    -------
    bool
        True if valid else False

    """
    try:
        dt.datetime.fromisoformat(d)
    except ValueError:
        return False

    return True


def convert_date(date_iso: str, target_tz: str) -> dt.datetime:
    """Convert a ISO timestamp to a `datetime` object with a target timezone.

    Parameters
    ----------
    date_iso : str
        ISO timestamp to convert
    target_tz : str
        Target timezone

    Returns
    -------
    dt.datetime
        Resulting object with the target timezone

    """
    from zoneinfo import ZoneInfo

    timezone = ZoneInfo(key=target_tz)
    result = dt.datetime.fromisoformat(date_iso).astimezone(timezone)

    return result
