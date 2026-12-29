import pytest

from s2l.libs.parse import ParsedReview


def test_process_review():
    """Test `process_review`."""
    from bs4 import BeautifulSoup

    from s2l.libs.parse import process_review

    html = """<h1 data-testid="review-title">Whatever title that is</h1>
    <div data-testid="review-content"><p>That is the first paragraph</p><br/><p>This is the second paragraph <a href="https://link.to.review" rel="noopener noreferrer" target="_blank">Lorem ipsum <strong>bold</strong>,</a> the sentence is finished. </p><br/><p>Last paragraph in <strong><em>strong italic</em></strong>). </p></div>
    """

    expected = '<b>Whatever title that is</b>\n\n<p>That is the first paragraph</p>\n\n<p>This is the second paragraph <a href="https://link.to.review">Lorem ipsum <strong>bold</strong>,</a> the sentence is finished. </p>\n\n<p>Last paragraph in <strong><em>strong italic</em></strong>). </p>'

    soup = BeautifulSoup(html, "html.parser")
    review = ParsedReview(
        soup.find("h1", attrs={"data-testid": "review-title"}),
        soup.find("div", attrs={"data-testid": "review-content"}),
    )

    output = process_review(review)
    assert output == expected


def test_get_data_batch():
    """Test `get_data_batch`."""
    from s2l.libs.parse import get_data_batch
    from s2l.libs.user_prefs import UserPrefs

    with pytest.raises(ValueError):
        # No account
        up = UserPrefs(
            "fdqsbuiofazbuebfqlsbdfq", watchlist=False, delay=5, tv=False, reviews=False
        )
        get_data_batch(up, "movie", 0, "Mozilla/5.0")

        up = UserPrefs("vsv", watchlist=False, delay=5, tv=False, reviews=False)

        # Neither `movies` nor `tvShow`
        get_data_batch(up, "neithermoviesnortvshow", 0, "Mozilla/5.0")
        # Neither `DONE` nor `WISH`
        get_data_batch(up, "neitherdonenorwish", 0, "Mozilla/5.0")
