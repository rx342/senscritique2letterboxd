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
