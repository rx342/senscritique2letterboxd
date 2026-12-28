def test_movies_with_reviews():
    from s2l.libs.parse import get_data

    item_action = "DONE"
    universes = ["movie"]

    results = []
    for universe in universes:
        results += get_data("vsv", "Mozilla/5.0", universe, True, item_action)

    assert len(results) > 0


def test_movies_and_tvshows_with_reviews():
    from s2l.libs.parse import get_data

    item_action = "DONE"
    universes = ["movie", "tvShow"]

    results = []
    for universe in universes:
        results += get_data("vsv", "Mozilla/5.0", universe, True, item_action)

    assert len(results) > 0


def test_watchlist_movies():
    from s2l.libs.parse import get_data

    item_action = "WISH"
    universes = ["movie"]

    results = []
    for universe in universes:
        results += get_data("vsv", "Mozilla/5.0", universe, False, item_action)

    assert len(results) > 0


def test_watchlist_movies_and_tvshows():
    from s2l.libs.parse import get_data

    item_action = "WISH"
    universes = ["movie", "tvShow"]

    results = []
    for universe in universes:
        results += get_data("vsv", "Mozilla/5.0", universe, False, item_action)

    assert len(results) > 0
