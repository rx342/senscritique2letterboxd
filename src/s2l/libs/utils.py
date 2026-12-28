from rich import print
from rich.table import Table


def pretty_table(
    data: list[dict[str, str]], num_elements: int = 5, lim_review: int = 70
):
    """Pretty print table with `rich`

    Parameters
    ----------
    data : list[dict[str, str]]
        List of dictionaries containing the data
    num_elements : int
        Number of elements to print
    lim_review : int
        Number of maximal characters in the review

    """

    if len(data):
        add_watched_date = False
        add_review = False

        table = Table(title=f"{num_elements} last elements", show_header=True)
        table.add_column("Title")
        table.add_column("Date")
        table.add_column("Rating")

        add_watched_date = "WatchedDate" in data[0]
        if add_watched_date:
            table.add_column("Watched")
        add_review = "Review" in data[0]
        if add_review:
            table.add_column("Review")

        for x in data[:num_elements]:
            items = [x["Title"], x["Year"], x["Rating10"]]

            if add_watched_date:
                items.append(x["WatchedDate"])
            if add_review:
                review = x["Review"]
                if len(review) > lim_review:
                    short_review = review[:lim_review] + "..."
                else:
                    short_review = review

                items.append(short_review)

            table.add_row(*items)

        print(table)
