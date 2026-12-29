def test_valid_date():
    """Test `valid_date`."""
    import random

    from s2l.libs.date import valid_date

    for _ in range(100):
        day = random.randint(1, 27)
        month = random.randint(1, 12)
        year = random.randint(1, 2050)
        assert valid_date(f"{year:04}-{month:02}-{day:02}")

    for _ in range(100):
        month = random.randint(1, 12)
        year = random.randint(1, 2050)
        assert not valid_date(f"{year:04}-{month:02}-00")
        assert not valid_date(f"{year:04}-{month:02}-32")


def test_convert_date():
    """Test `valid_date`."""
    import datetime as dt
    from zoneinfo import ZoneInfo

    from s2l.libs.date import convert_date

    timezone_name = "CET"
    tzinfo = ZoneInfo(key=timezone_name)

    # Regular hours
    inputs = [
        "2024-02-02T23:00:00.000Z",
        "2024-01-23T23:00:00.000Z",
        "2024-01-07T23:00:00.000Z",
        "2023-11-02T23:00:00.000Z",
        "2023-10-31T23:00:00.000Z",
    ]
    expected = [
        dt.datetime(2024, 2, 3, 0, 0, tzinfo=tzinfo),
        dt.datetime(2024, 1, 24, 0, 0, tzinfo=tzinfo),
        dt.datetime(2024, 1, 8, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 11, 3, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 11, 1, 0, 0, tzinfo=tzinfo),
    ]

    for i, e in zip(inputs, expected):
        assert e == convert_date(i, timezone_name)

    # Daylight saving time
    inputs = [
        "2023-10-07T22:00:00.000Z",
        "2023-10-03T22:00:00.000Z",
        "2023-09-02T22:00:00.000Z",
        "2023-08-31T22:00:00.000Z",
        "2023-08-16T22:00:00.000Z",
        "2023-08-06T22:00:00.000Z",
        "2023-08-02T22:00:00.000Z",
    ]
    expected = [
        dt.datetime(2023, 10, 8, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 10, 4, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 9, 3, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 9, 1, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 8, 17, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 8, 7, 0, 0, tzinfo=tzinfo),
        dt.datetime(2023, 8, 3, 0, 0, tzinfo=tzinfo),
    ]

    for i, e in zip(inputs, expected):
        assert e == convert_date(i, timezone_name)
