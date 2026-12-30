from s2l.libs.universe import Universe
from s2l.libs.user_prefs import UserPrefs


def test_movies_with_reviews():
    """Test if we can extract movies with reviews for `vsv` account."""
    from s2l.libs.parse import get_data

    up = UserPrefs(username="vsv", watchlist=False, delay=5, tv=False, reviews=True)
    universes = [Universe.MOVIE]

    results = []
    for universe in universes:
        results += get_data(up, universe, "Mozilla/5.0")

    assert len(results) > 0


def test_movies_and_tvshows_with_reviews():
    """Test if we can extract movies and TV shows with reviews for `vsv` account."""
    from s2l.libs.parse import get_data

    up = UserPrefs(username="vsv", watchlist=False, delay=5, tv=True, reviews=True)
    universes = [Universe.MOVIE, Universe.TV]

    results = []
    for universe in universes:
        results += get_data(up, universe, "Mozilla/5.0")

    assert len(results) > 0


def test_watchlist_movies():
    """Test if we can extract movies watchlist for `vsv` account."""
    from s2l.libs.parse import get_data

    up = UserPrefs("vsv", watchlist=True, delay=5, tv=False, reviews=False)
    universes = [Universe.MOVIE]

    results = []
    for universe in universes:
        results += get_data(up, universe, "Mozilla/5.0")

    assert len(results) > 0


def test_watchlist_movies_and_tvshows():
    """Test if we can extract movies and TV shows watchlist for `vsv` account."""
    from s2l.libs.parse import get_data

    up = UserPrefs(username="vsv", watchlist=True, delay=5, tv=True, reviews=False)
    universes = [Universe.MOVIE, Universe.TV]

    results = []
    for universe in universes:
        results += get_data(up, universe, "Mozilla/5.0")

    assert len(results) > 0
