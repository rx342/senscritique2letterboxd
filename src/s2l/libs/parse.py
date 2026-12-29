import datetime as dt
import json
import logging
from time import sleep

import requests
from bs4 import Tag
from rich.progress import Progress

logger = logging.getLogger(__name__)


def get_review(review_url: str, user_agent: str) -> dict[str, Tag | None]:
    """Return the HTML review

    Parameters
    ----------
    review_url : str
        The review URL
    user_agent : str
        User agent

    Returns
    -------
    dict[str, Tag]
        Dictionary containing the title and the content of the review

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

    return {"title": title, "content": content}


def process_review(review: dict[str, Tag | None]) -> str:
    """Process the review to make it compatible with Letterboxd.

    Specifically:
        - Convert `<br>` to newlines `\n`
        - Convert the title `<h1>` to bold `<b>`
        - Remove `rel` and `target` key for `<a href>`

    Parameters
    ----------
    review : dict[str, Tag | None]
        Review to process

    Returns
    -------
    str
        Processed review

    """

    result = ""

    review_title = review["title"]
    if review_title is not None:
        title = review_title.get_text()
        result = f"<b>{title}</b>"

    review_content = review["content"]
    if review_content is not None and isinstance(review_content, Tag):
        for elem in review_content.find_all("br"):
            elem.replace_with(f"\n\n{elem.text}")

        for elem in review_content.find_all("a", href=True):
            del elem["rel"], elem["target"]

        content = "".join(map(str, review_content.contents))
        result += f"\n\n{content}"

    logger.debug(f"Processed review: {result}")

    return result


def send_post(
    username: str,
    user_agent: str,
    offset: int,
    add_review: bool,
    universe: str,
    action: str,
) -> dict:
    """Send POST request

    Parameters
    ----------
    username : str
        Senscritique username
    user_agent : str
        User agent
    offset : int
        Offset value
    add_review : bool
        Add review
    universe : str
        "movie" or "tvShow"
    action : str
        "DONE" or "WISH"

    Returns
    -------
    dict
         Dictionary containing the result from the POST request

    """
    if universe == "movie":
        int_univ = 1
    elif universe == "tvShow":
        int_univ = 4
    else:
        raise ValueError("`universe` is neither 'movie' nor 'tvShow'")

    if action not in ["DONE", "WISH"]:
        raise ValueError("`action` is neither 'DONE' nor 'WISH'")

    int_univ = 1 if universe == "movie" else 4
    url = f"https://www.senscritique.com/{username}/collection?universe={int_univ}"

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
        f'"action": "{action}", '
        f'"offset": {offset}, '
        f'"universe": "{universe}", '
        f'"username": "{username}"'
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


def get_data_batch(
    username: str,
    user_agent: str,
    offset: int = 0,
    add_review: bool = False,
    universe: str = "movie",
    action: str = "DONE",
) -> dict[str, object]:
    """Send POST request and parse its result

    Parameters
    ----------
    username : str
        Senscritique username
    user_agent : str
        User agent
    offset : int
        Offset value
    add_review : bool
        Add review
    universe : str
        "movie" or "tvShow"
    action : str
        "DONE" or "WISH"

    Returns
    -------
    dict[str, object]
         Dictionary containing formatted results from the request

    """

    from zoneinfo import ZoneInfo

    from s2l.libs.date import valid_date

    timezone_name = dt.datetime.now().astimezone().tzname()
    if timezone_name is None:
        raise ValueError("Timezone name is `None`.")

    timezone = ZoneInfo(key=timezone_name)
    d = send_post(username, user_agent, offset, add_review, universe, action)

    if d["data"]["user"] is None:
        raise ValueError(f"Member named `{username}` does not exist")

    collection = d["data"]["user"]["collection"]

    if collection["total"] == 0:
        return {"num_total": 0, "collection": []}

    items = []
    for x in collection["products"]:
        item = {
            "Title": x["originalTitle"] if x["originalTitle"] else x["title"],
            "Year": str(x["yearOfProduction"]),
            "Rating10": str(x["otherUserInfos"]["rating"]),
        }

        if action == "DONE":
            date = x["otherUserInfos"]["dateDone"]

            if date is None or not valid_date(date):
                date_str = ""
            else:
                date_tz = dt.datetime.fromisoformat(date).astimezone(timezone)
                date_str = date_tz.strftime("%Y-%m-%d")

            item.update({"WatchedDate": date_str})

            if add_review:
                if x["otherUserInfos"]["isReviewed"]:
                    review_url = x["otherUserInfos"]["review"]["url"]
                    review = get_review(review_url, user_agent)
                    processed_review = process_review(review)
                    item.update({"Review": processed_review})
                else:
                    item.update({"Review": ""})

        items.append(item)

    results = {
        "num_total": collection["total"],
        "collection": items,
    }
    logger.debug(f"Batch processed: {results}")

    return results


def get_data(
    username: str,
    user_agent: str,
    universe: str = "movie",
    add_review: bool = False,
    action: str = "DONE",
    delay: float = 5,
) -> list[dict[str, object]]:
    """Send POST request

    Parameters
    ----------
    username : str
        Senscritique username
    user_agent : str
        User agent
    universe : str
        "movie" or "tvShow"
    add_review : bool
        Add review
    action : str
        "DONE" or "WISH"
    delay : float
        Number of seconds to wait between each batch to avoid rate limit

    Returns
    -------
    list[dict[str, object]]
        List of all formatted results

    """

    results = []
    offset = 0
    data = get_data_batch(username, user_agent, offset, add_review, universe, action)
    sleep(delay)
    num_total = data["num_total"]
    len_data = len(data["collection"])  # type: ignore
    results += data["collection"]  # type: ignore
    offset += len_data

    str_el = "films" if universe == "movie" else "TV shows"

    with Progress() as progress:
        task = progress.add_task(
            f"Collecting [bold violet]{str_el}[/bold violet]",
            total=num_total,  # type: ignore
        )
        while offset < num_total:  # type: ignore
            data = get_data_batch(
                username, user_agent, offset, add_review, universe, action
            )
            sleep(delay)

            len_data = len(data["collection"])  # type: ignore
            results += data["collection"]
            offset += len_data
            progress.update(task, advance=len_data)

    return results
