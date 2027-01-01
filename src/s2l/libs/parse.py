import datetime as dt
import json
import logging
from dataclasses import dataclass, field
from time import sleep
from typing import TypeAlias

import requests
from bs4 import Tag
from rich.progress import Progress

from s2l.libs.action import Action
from s2l.libs.universe import Universe
from s2l.libs.user_prefs import UserPrefs

logger = logging.getLogger(__name__)


POSTResult: TypeAlias = dict
RawProduct: TypeAlias = dict


@dataclass
class RawCollection:
    num_total: int
    products: list[RawProduct]


@dataclass
class ParsedReview:
    title: Tag | None
    content: Tag | None


@dataclass
class ParsedMovie:
    title: str
    directors: list[str] = field(default_factory=list)
    year: int | None = None
    rating: int | None = None
    watched_date: str | None = None
    review: str | None = None


@dataclass
class ParsedBatch:
    num_total: int
    collection: list[ParsedMovie]


@dataclass
class ParsedCollection:
    num_total: int
    collection: list[ParsedMovie]


def get_review(review_url: str, user_agent: str) -> ParsedReview:
    """Return the HTML review

    Parameters
    ----------
    review_url : str
        The review URL
    user_agent : str
        User agent

    Returns
    -------
    ParsedReview
        Object title and the content of the review

    """

    from urllib.request import Request, urlopen

    from bs4 import BeautifulSoup

    url = f"https://www.senscritique.com{review_url}"
    logger.debug(f"Review URL: {url}")

    request = Request(url=url, headers={"User-Agent": user_agent})

    with urlopen(request) as f:
        data = f.read()

    soup = BeautifulSoup(data, "html.parser")

    title = soup.find("h1", attrs={"data-testid": "review-title"})
    logger.debug(f"Review title: {title}")

    content = soup.find("div", attrs={"data-testid": "review-content"})
    logger.debug(f"Review content: {content}")

    return ParsedReview(title=title, content=content)


def process_review(review: ParsedReview) -> str:
    """Process the review to make it compatible with Letterboxd.

    Specifically:
        - Convert `<br>` to newlines `\n`
        - Convert the title `<h1>` to bold `<b>`
        - Remove `rel` and `target` key for `<a href>`
        - Remove `<spoiler>`

    Parameters
    ----------
    review : ParsedReview
        Review to process

    Returns
    -------
    str
        Processed review

    """

    result = ""

    if review.title is not None:
        title = review.title.get_text()
        result = f"<b>{title}</b>"

    if review.content is not None and isinstance(review.content, Tag):
        for elem in review.content.find_all("br"):
            elem.replace_with(f"\n\n{elem.text}")

        for elem in review.content.find_all("a", href=True):
            del elem["rel"], elem["target"]

        for elem in review.content.find_all("spoiler"):
            elem.replace_with(f"{elem.contents[0]}")

        content = "".join(map(str, review.content.contents))
        result += f"\n\n{content}"

    logger.debug(f"Processed review: {result}")

    return result


def send_post(
    user_prefs: UserPrefs,
    universe: Universe,
    offset: int,
    user_agent: str,
) -> POSTResult:
    """Send POST request

    Parameters
    ----------
    user_prefs : UserPrefs
        User preferences
    universe : Universe
        Universe
    offset : int
        Offset value
    user_agent : str
        User agent

    Returns
    -------
    POSTResult
         Object containing the result from the POST request

    """
    url = f"https://www.senscritique.com/{user_prefs.username}/collection?universe={int(universe)}"

    query = (
        '{"query":"query UserCollection($action: ProductAction, '
        "$categoryId: Int, $gameSystemId: Int, $genreId: Int, $isAgenda: "
        "Boolean, $keywords: String, $limit: Int, $month: Int, $offset: "
        "Int, $order: CollectionSort, $showTvAgenda: Boolean, "
        "$universe: String, $username: String, "
        "$versus: Boolean, $year: Int, $yearDateDone: Int, "
        "$yearDateRelease: Int) { user(username: $username) { "
        "...UserMinimal ...ProfileStats notificationSettings "
        "{ alertAgenda __typename } collection( "
        "action: $action categoryId: $categoryId gameSystemId: "
        "$gameSystemId genreId: $genreId isAgenda: "
        "$isAgenda keywords: $keywords limit: $limit "
        "month: $month offset: $offset order: $order "
        "showTvAgenda: $showTvAgenda universe: $universe "
        "versus: $versus year: $year yearDateDone: "
        "$yearDateDone yearDateRelease: $yearDateRelease ) "
        "{ total filters { action { count label value __typename "
        "} category { count label value __typename } gamesystem { "
        "count label value __typename } genre { count label "
        "value __typename } monthDateDone { count label "
        "value __typename } releaseDate { count label value __typename "
        "} universe { count label value __typename } yearDateDone { "
        "count label value __typename } __typename } products { "
        "...ProductList episodeNumber seasonNumber "
        "totalEpisodes preloadedParentTvShow { "
        "...ProductList __typename } scoutsAverage "
        "{ average count __typename } "
        " currentUserInfos { ...ProductUserInfos "
        "__typename } otherUserInfos(username: $username) "
        "{ ...ProductUserInfos lists { id label listSubtype url "
        "__typename } review { id title url __typename } "
        " __typename } __typename } tvProducts { infos { channel { "
        "id label __typename } showTimes { id dateEnd "
        "dateStart __typename } __typename "
        "} product { ...ProductList __typename "
        "} __typename } __typename } __typename }}"
        "fragment UserMinimal on User { ...UserNano settings { "
        "about birthDate country dateLastSession "
        "displayedName email firstName gender lastName "
        "privacyName privacyProfile showAge showProfileType "
        "urlWebsite username zipCode __typename } __typename}"
        "fragment UserNano on User { following id isBlocked isScout "
        "name url username medias { avatar __typename } "
        "__typename}fragment ProductList on Product { category channel "
        "dateRelease dateReleaseEarlyAccess dateReleaseJP "
        "dateReleaseOriginal dateReleaseUS displayedYear duration "
        "frenchReleaseDate id numberOfSeasons originalRun "
        "originalTitle rating slug subtitle title universe url "
        "yearOfProduction tvChannel { name url __typename } "
        "countries { id name __typename } gameSystems { "
        "id label __typename } medias { picture __typename "
        "} genresInfos { label __typename } artists { name "
        "person_id url __typename } authors { name "
        "person_id url __typename } creators { name "
        "person_id url __typename } developers { name "
        "person_id url __typename } directors { name "
        "person_id url __typename } pencillers { name "
        "person_id url __typename } __typename}fragment "
        "ProductUserInfos on ProductUserInfos { dateDone "
        "hasStartedReview isCurrent id isDone isListed isRecommended "
        "isRejected isReviewed isWished productId rating userId "
        "numberEpisodeDone lastEpisodeDone { episodeNumber id "
        "season { seasonNumber id episodes { "
        "title id episodeNumber __typename } "
        " __typename } __typename } gameSystem { id label "
        "__typename } review { url __typename } __typename}"
        "fragment ProfileStats on User { likePositiveCountStats { "
        "contact feed list paramIndex review total "
        "__typename } stats { collectionCount diaryCount "
        "listCount followerCount ratingCount reviewCount "
        'scoutCount __typename } __typename}"'
    )
    query += (
        ', "variables":{'
        f'"action": "{user_prefs.action}", '
        f'"offset": {offset}, '
        f'"universe": "{universe}", '
        f'"username": "{user_prefs.username}"'
        "}}"
    )

    x = requests.post(
        url,
        data=query,
        headers={
            "Host": "apollo.senscritique.com",
            "Content-Type": "application/json",
            "Referer": url,
            "Accept": "application/json",
            "User-Agent": user_agent,
        },
    )

    result = json.loads(x.text)
    logger.debug(f"POST result: {result}")
    return result


def user_exists_from_post(x: POSTResult) -> bool:
    """Check if the user exists in the POST result `x`

    Parameters
    ----------
    x : POSTResult
        Result from POST

    Returns
    -------
    bool
        `True` if user exists else `False`

    """
    return x["data"]["user"]


def get_collection_from_post(x: POSTResult) -> RawCollection:
    """Return the collection of a user from the POST result

    Parameters
    ----------
    x : POSTResult
        Result from POST

    Returns
    -------
    RawCollection
        User collection

    """
    c = x["data"]["user"]["collection"]
    result = RawCollection(
        num_total=c["total"],
        products=c["products"],
    )

    return result


def get_title_from_product(p: RawProduct) -> str:
    """Return the product title

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    str
        Product title

    """
    if p["originalTitle"]:
        return p["originalTitle"]

    return p["title"]


def get_directors_from_product(p: RawProduct) -> list[str]:
    """Get directors from product

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    list[str]
        List of directors full name

    """
    directors = p["directors"]
    result = [director["name"] for director in directors]

    return result


def get_year_from_product(p: RawProduct) -> int | None:
    """Return the product release date year.

    We use by priority (highest to lowest):
        - dateReleaseOriginal
        - dateRelease
        - displayedYear

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    int
        Product year

    """

    # NOTE: we extract the year manually instead of using `datetime`
    # because some dates are wrong (e.g. `2026-01-00`)
    def extract_year(d: str) -> int:
        """Extract year from a string of format "YYYY-MM-DD"

        Parameters
        ----------
        d : str
            String to extract the year from

        Returns
        -------
        str
            Year

        """
        year = d.split("-")[0]
        return int(year)

    year = None

    date_release_original = p["dateReleaseOriginal"]
    date_release = p["dateRelease"]
    displayed_year = p["displayedYear"]

    if date_release_original:
        year = extract_year(date_release_original)
    elif date_release:
        year = extract_year(date_release)
    elif displayed_year:
        year = int(displayed_year)

    return year


def get_rating_from_product(p: RawProduct) -> int | None:
    """Return the user rating for product

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    int
        Rating (out of 10)

    """
    rating = p["otherUserInfos"]["rating"]
    if rating:
        return int(rating)

    return None


def get_watched_date_from_product(p: RawProduct) -> str:
    """Return the user watched date for product

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    str
        Watched date in ISO format

    """
    return p["otherUserInfos"]["dateDone"]


def has_reviewed_product(p: RawProduct) -> bool:
    """Check if user has reviewed the product

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    bool
        `True` if reviewed else `False`

    """
    return p["otherUserInfos"]["isReviewed"]


def get_review_url_from_product(p: RawProduct) -> str:
    """Return the review URL for product

    Parameters
    ----------
    p : RawProduct
        Product

    Returns
    -------
    str
        Review URL

    """
    return p["otherUserInfos"]["review"]["url"]


def get_data_batch(
    user_prefs: UserPrefs,
    universe: Universe,
    offset: int,
    user_agent: str,
) -> ParsedBatch:
    """Send POST request and parse its result

    Parameters
    ----------
    user_prefs : UserPrefs
        User preferences
    universe : Universe
        Universe
    offset : int
        Offset value
    user_agent : str
        User agent

    Returns
    -------
    ParsedBatch
         Object containing formatted results from the request

    """

    from s2l.libs.date import convert_date, valid_date

    timezone_name = dt.datetime.now().astimezone().tzname()
    if timezone_name is None:
        raise ValueError("Timezone name is `None`.")

    d = send_post(user_prefs, universe, offset, user_agent)

    if not user_exists_from_post(d):
        raise ValueError(f"Member named `{user_prefs.username}` does not exist")

    collection = get_collection_from_post(d)

    if collection.num_total == 0:
        return ParsedBatch(num_total=0, collection=[])

    items = []
    for p in collection.products:
        title = get_title_from_product(p)
        directors = get_directors_from_product(p) if universe == Universe.MOVIE else []
        year = get_year_from_product(p)
        rating = get_rating_from_product(p)
        watched_date = None
        review = None

        if user_prefs.action == Action.DONE:
            date = get_watched_date_from_product(p)

            if date and valid_date(date):
                date_tz = convert_date(date, timezone_name)
                watched_date = date_tz.strftime("%Y-%m-%d")

            if user_prefs.reviews and has_reviewed_product(p):
                review_url = get_review_url_from_product(p)
                review = process_review(get_review(review_url, user_agent))

        items.append(
            ParsedMovie(
                title=title,
                directors=directors,
                year=year,
                rating=rating,
                watched_date=watched_date,
                review=review,
            )
        )

    results = ParsedBatch(
        num_total=collection.num_total,
        collection=items,
    )
    logger.debug(f"Batch processed: {results}")

    return results


def get_data(
    user_prefs: UserPrefs,
    universe: Universe,
    user_agent: str,
) -> list[ParsedMovie]:
    """Send POST request

    Parameters
    ----------
    user_prefs : UserPrefs
        User preferences
    universe : Universe
        Universe
    user_agent : str
        User agent

    Returns
    -------
    list[ParsedMovie]
        List of all parsed movies

    """

    results = []
    offset = 0
    data = get_data_batch(user_prefs, universe, offset, user_agent)
    sleep(user_prefs.delay)

    num_total = data.num_total
    collection_size = len(data.collection)
    results += data.collection
    offset += collection_size

    collection_type = ""
    match universe:
        case Universe.MOVIE:
            collection_type = "films"
        case Universe.TV:
            collection_type = "TV shows"

    with Progress() as progress:
        task = progress.add_task(
            f"Collecting [bold violet]{collection_type}[/bold violet]",
            total=num_total,
        )
        while offset < num_total:
            data = get_data_batch(user_prefs, universe, offset, user_agent)
            sleep(user_prefs.delay)

            collection_size = len(data.collection)
            results += data.collection
            offset += collection_size
            progress.update(task, advance=collection_size)

    return results
