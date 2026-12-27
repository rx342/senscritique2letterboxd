import csv

from rich.progress import track


def write_csv(path: str, data: list[dict[str, str]], limit: int = 1900):
    """Write the CSV

    Parameters
    ----------
    path : str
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
                output_path = path.replace(".csv", f"_{i}.csv")

            with open(output_path, "w", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=labels)
                writer.writeheader()

                for elem in data[(i - 1) * limit : i * limit]:
                    writer.writerow(elem)
