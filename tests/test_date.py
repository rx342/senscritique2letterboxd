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
