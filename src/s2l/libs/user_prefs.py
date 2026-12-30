import logging
from dataclasses import dataclass, field

from s2l.libs.action import Action
from s2l.libs.universe import Universe

logger = logging.getLogger(__name__)


@dataclass
class UserPrefs:
    username: str
    watchlist: bool
    delay: int
    tv: bool
    reviews: bool
    action: Action = field(init=False)
    universes: list[Universe] = field(init=False)

    def __post_init__(self):
        self.action = Action.WISH if self.watchlist else Action.DONE
        logger.debug(f"Action: {self.action}")

        if self.tv:
            self.universes = [Universe.MOVIE, Universe.TV]
        else:
            self.universes = [Universe.MOVIE]
        logger.debug(f"Universes: {self.universes}")
