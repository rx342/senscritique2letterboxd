import logging
from importlib.metadata import version
from pathlib import Path

from rich import print
from rich.logging import RichHandler

from s2l.libs.interactive import get_user_inputs
from s2l.libs.io import write_csv
from s2l.libs.parse import get_data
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
        user_inputs = get_user_inputs()
        item_action = "WISH" if user_inputs["watchlist"] else "DONE"
        universes = ["movie", "tvShow"] if user_inputs["tv"] else ["movie"]
        username = user_inputs["username"]
        add_reviews = user_inputs["reviews"]
        delay = user_inputs["delay"]
    else:
        if p_args.username is None:
            parser.error("--username is required unless --interactive is set.")

        item_action = "WISH" if p_args.watchlist_only else "DONE"
        universes = ["movie", "tvShow"] if p_args.add_tv else ["movie"]
        username = p_args.username
        add_reviews = p_args.add_reviews
        delay = p_args.delay

    logger.debug(f"Item: {item_action}")
    logger.debug(f"Universes: {universes}")
    logger.debug(f"Username: {username}")
    logger.debug(f"Reviews: {add_reviews}")
    logger.debug(f"User agent: {p_args.user_agent}")
    logger.debug(f"Delay: {delay}sec")

    results = []

    for universe in universes:
        results += get_data(
            username,  # type: ignore
            p_args.user_agent,
            universe,
            add_reviews,  # type: ignore
            item_action,
            delay,  # type: ignore
        )

    if len(results) > 0:
        print(f"[bold green]Done:[/bold green] found {len(results)} elements!")
        pretty_table(results, num_elements=5, lim_review=70)
        write_csv(p_args.output, results)
    else:
        print(f"[bold red]Done:[/bold red] found {len(results)} element :(")
