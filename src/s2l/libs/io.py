import csv
import logging
from pathlib import Path

from rich.progress import track

from s2l.libs.parse import ParsedMovie

logger = logging.getLogger(__name__)


def write_csv(path: Path, movies: list[ParsedMovie], limit: int = 1900):
    """Write the CSV

    Parameters
    ----------
    path : Path
        Output path
    movies : list[ParsedMovie]
        List of movies
    limit : int
        Letterboxd has a limit of 1900 movies

    """

    header = ["Title", "Directors", "Year", "Rating10", "WatchedDate", "Review"]

    if movies:
        num_elements = len(movies)
        parts = num_elements // limit

        output_paths = []
        for i in track(range(1, parts + 2), "Writing CSV parts"):
            if parts == 0:
                output_path = path
            else:
                parent_dir = path.parent
                output_name = path.name
                new_name = output_name.replace(".csv", f"_{i}.csv")
                output_path = parent_dir / new_name

            output_paths.append(output_path)

            with open(output_path, "w", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=header)
                writer.writeheader()

                for movie in movies[(i - 1) * limit : i * limit]:
                    writer.writerow(
                        {
                            "Title": movie.title,
                            "Directors": ", ".join(movie.directors),
                            "Year": movie.year,
                            "Rating10": movie.rating,
                            "WatchedDate": movie.watched_date,
                            "Review": movie.review,
                        }
                    )

                logger.debug(f"Wrote into {output_path}")

        logger.info(f"Export saved in {', '.join([str(p) for p in output_paths])}")
