import csv
import logging
from pathlib import Path

from rich.progress import track

logger = logging.getLogger(__name__)


def write_csv(path: Path, data: list[dict[str, str]], limit: int = 1900):
    """Write the CSV

    Parameters
    ----------
    path : Path
        Output path
    data : list[dict[str, str]]
        List of dictionaries containing the data
    limit : int
        Letterboxd has a limit of 1900 movies

    """

    if len(data) > 0:
        labels = data[0].keys()
        num_elements = len(data)
        parts = num_elements // limit

        for i in track(range(1, parts + 2), "Writing CSV parts"):
            if parts == 0:
                output_path = path
            else:
                parent_dir = path.parent
                output_name = path.name
                new_name = output_name.replace(".csv", f"_{i}.csv")
                output_path = parent_dir / new_name

            with open(output_path, "w", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=labels)
                writer.writeheader()

                for elem in data[(i - 1) * limit : i * limit]:
                    writer.writerow(elem)

                logger.debug(f"Wrote into {output_path}")
