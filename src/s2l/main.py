import logging
from importlib.metadata import version
from pathlib import Path

from rich import print
from rich.logging import RichHandler

from s2l.libs.interactive import ask_user
from s2l.libs.io import write_csv
from s2l.libs.parse import get_data
from s2l.libs.user_prefs import UserPrefs
from s2l.libs.utils import pretty_table


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--version", "-v", action="version", version=version("s2l"))
    parser.add_argument(
        "--interactive",
        "-i",
        action=argparse.BooleanOptionalAction,
        help="Interactive mode",
    )
    parser.add_argument(
        "--username", "-u", type=str, default=None, help="Your username"
    )
    parser.add_argument(
        "--add_tv", action=argparse.BooleanOptionalAction, help="Add TV shows"
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        required=False,
        default=Path("output.csv"),
        help="Output CSV path",
    )
    parser.add_argument(
        "--add_reviews",
        action=argparse.BooleanOptionalAction,
        help="Add reviews",
    )
    parser.add_argument(
        "--watchlist_only",
        action=argparse.BooleanOptionalAction,
        help="Extract only watchlist items",
    )
    parser.add_argument(
        "--user_agent",
        type=str,
        required=False,
        default="Mozilla/5.0",
        help="User agent",
    )
    parser.add_argument(
        "--delay",
        "-d",
        type=float,
        default=5,
        help="Number of seconds to wait between each batch download to avoid rate limit",
    )
    parser.add_argument(
        "--debug", action=argparse.BooleanOptionalAction, help="Enable debug logs"
    )
    p_args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if p_args.debug else logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler()],
    )
    logger = logging.getLogger(__name__)

    if p_args.interactive:
        logger.debug("Interactive mode")
        user_prefs = ask_user()
    else:
        if p_args.username is None:
            parser.error("--username is required unless --interactive is set.")

        user_prefs = UserPrefs(
            p_args.username,
            p_args.watchlist_only,
            p_args.delay,
            p_args.add_tv,
            p_args.add_reviews,
        )

    logger.debug(f"Username: {user_prefs.username}")
    logger.debug(f"Add TV shows: {user_prefs.tv}")
    logger.debug(f"Add reviews: {user_prefs.reviews}")
    logger.debug(f"Watchlist mode: {user_prefs.watchlist}")
    logger.debug(f"Delay: {user_prefs.delay} sec")
    logger.debug(f"User agent: {p_args.user_agent}")

    results = []

    universes = ["movie", "tvShow"] if user_prefs.tv else ["movie"]
    for universe in universes:
        results += get_data(
            user_prefs,
            universe,
            p_args.user_agent,
        )

    if len(results) > 0:
        print(f"[bold green]Done:[/bold green] found {len(results)} elements!")
        pretty_table(results, num_elements=5, limit_review=70)
        write_csv(p_args.output, results)
    else:
        print(f"[bold red]Done:[/bold red] found {len(results)} element :(")
