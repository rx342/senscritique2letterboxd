from dataclasses import dataclass, field

from s2l.libs.universe import Universe


@dataclass
class UserPrefs:
    username: str
    watchlist: bool
    delay: int
    tv: bool
    reviews: bool
    action: str = field(init=False)
    universes: list[Universe] = field(init=False)

    def __post_init__(self):
        self.action = "WISH" if self.watchlist else "DONE"

        if self.tv:
            self.universes = [Universe.MOVIE, Universe.TV]
        else:
            self.universes = [Universe.MOVIE]
