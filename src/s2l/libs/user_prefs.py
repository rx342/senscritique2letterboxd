from dataclasses import dataclass, field


@dataclass
class UserPrefs:
    username: str
    watchlist: bool
    delay: int
    tv: bool
    reviews: bool
    action: str = field(init=False)

    def __post_init__(self):
        self.action = "WISH" if self.watchlist else "DONE"
