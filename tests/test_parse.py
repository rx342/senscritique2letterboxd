import pytest


def test_get_data_batch():
    """Test `get_data_batch`."""
    from s2l.libs.parse import get_data_batch

    with pytest.raises(ValueError):
        # No account
        get_data_batch("fdqsbuiofazbuebfqlsbdfq", "Mozilla/5.0")
        # Neither `movies` nor `tvShow`
        get_data_batch(
            "fdqsuiflazbazdfqs", "Mozilla/5.0", universe="neithermoviesnortvshow"
        )
        # Neither `DONE` nor `WISH`
        get_data_batch("fdzubazea", "Mozilla/5.0", action="neitherdonenorwish")
