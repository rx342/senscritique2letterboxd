from dataclasses import dataclass, field

from s2l.libs.action import Action
from s2l.libs.universe import Universe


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

        if self.tv:
            self.universes = [Universe.MOVIE, Universe.TV]
        else:
            self.universes = [Universe.MOVIE]
