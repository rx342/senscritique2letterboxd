from enum import Enum


class Universe(Enum):
    MOVIE = 1
    TV = 2

    def __str__(self):
        match self:
            case Universe.MOVIE:
                return "movie"
            case Universe.TV:
                return "tvShow"

    def __int__(self):
        match self:
            case Universe.MOVIE:
                return 1
            case Universe.TV:
                return 4
