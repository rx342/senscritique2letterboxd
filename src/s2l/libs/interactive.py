import questionary

from s2l.libs.user_prefs import UserPrefs


def ask_username() -> str:
    """Ask username

    Returns
    -------
    str
        username

    """
    username = questionary.text("What is your username?").ask()
    return username


def ask_delay() -> float:
    """Ask delay

    Returns
    -------
    float
        delay

    """

    def is_number(x):
        try:
            float(x)
            return True
        except ValueError:
            return False

    delay = questionary.text(
        "Delay in seconds between each batch download (to avoid rate limit)?",
        default="5",
        validate=is_number,
    ).ask()
    return float(delay)


def ask_watchlist() -> bool:
    """Ask the user if they want to only export watchlist

    Returns
    -------
    bool
        Returns True if only export watchlist, else False

    """
    answer = questionary.confirm(
        "Do you want to only export watchlist?", default=False
    ).ask()
    return answer


def ask_additional_options() -> dict[str, bool]:
    """Ask the user additional options

    Returns
    -------
    dict[str, bool]
        Dictionary containing user queries

    """
    selected = questionary.checkbox(
        "Do you want to add the following?",
        choices=["TV shows", "Reviews"],
    ).ask()

    result = {"tv": False, "reviews": False}
    for s in selected:
        if s == "TV shows":
            result["tv"] = True
        if s == "Reviews":
            result["reviews"] = True

    return result


def ask_user() -> UserPrefs:
    """Ask the user what they want

    Returns
    -------
    UserPrefs
        Object containing user preferences

    """
    answers = {
        "username": ask_username(),
        "watchlist": ask_watchlist(),
        "delay": ask_delay(),
    }
    answers.update(ask_additional_options())
    result = UserPrefs(**answers)

    return result
