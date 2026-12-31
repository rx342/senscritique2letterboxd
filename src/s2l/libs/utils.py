from rich import print
from rich.table import Table

from s2l.libs.parse import ParsedMovie


def pretty_table(
    movies: list[ParsedMovie], num_elements: int = 5, limit_review: int = 70
):
    """Pretty print table with `rich`

    Parameters
    ----------
    movies : list[ParsedMovie]
        List of movies
    num_elements : int
        Number of elements to print
    limit_review : int
        Number of maximal characters in the review

    """

    if movies:
        table = Table(title=f"{num_elements} last elements", show_header=True)
        table.add_column("Title")
        table.add_column("Directors")
        table.add_column("Date")
        table.add_column("Rating")
        table.add_column("Watched")
        table.add_column("Review")

        for movie in movies[:num_elements]:
            items = [
                movie.title,
                ", ".join(movie.directors),
                movie.year,
                movie.rating,
                movie.watched_date,
            ]

            short_review = None
            if movie.review:
                if len(movie.review) > limit_review:
                    short_review = movie.review[:limit_review] + "..."
                else:
                    short_review = movie.review

            items.append(short_review)
            table.add_row(*[str(i) for i in items])

        print(table)
