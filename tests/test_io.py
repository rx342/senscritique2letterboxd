import random
from pathlib import Path


def test_write_csv(tmpdir):
    """Test `write_csv`.

    Parameters
    ----------
    tmpdir : `pytest` fixture
        Path to temporary directory managed by `pytest`

    """

    from glob import glob
    from uuid import uuid4

    from s2l.libs.io import write_csv
    from s2l.libs.parse import ParsedMovie

    def get_content_from_csv(p: Path) -> list[ParsedMovie]:
        """Read content of `p` and return a list of `ParsedMovie`

        Parameters
        ----------
        p : Path
            Path to the CSV

        Returns
        -------
        list[ParsedMovie]
            Resulting list of movies

        """
        import csv

        result = []
        with open(p, "r") as f:
            next(f)  # skip header
            for row in csv.reader(f, delimiter=","):
                title, directors, year, rating = row[:4]
                if directors:
                    directors = directors.split(", ")
                else:
                    directors = []

                result.append(
                    ParsedMovie(
                        title=title,
                        year=int(year),
                        rating=int(rating),
                        directors=directors,
                    )
                )

        return result

    for i in range(100):
        parent_dir = Path(tmpdir) / f"exp_{i}"
        parent_dir.mkdir(exist_ok=True)
        output_path = parent_dir / "output.csv"
        num_entries = random.randint(1800, 10000)
        limit = random.randint(1800, 2100)

        data = [
            ParsedMovie(
                title=str(uuid4()),
                year=random.randint(0, 2019),
                rating=random.randint(1, 10),
                directors=[
                    str(uuid4()).replace("-", " ") for _ in range(random.randint(0, 3))
                ],
            )
            for _ in range(num_entries)
        ]
        write_csv(output_path, data, limit)

        outputs = glob(str(parent_dir / "*.csv"))
        num_outputs = len(outputs)

        cnt_entries = 0
        for p_ind, p in enumerate(sorted(outputs), 1):
            entries = get_content_from_csv(parent_dir / p)
            p_num_entries = len(entries)
            if p_ind == num_outputs:
                assert p_num_entries <= limit
            else:
                assert p_num_entries == limit

            assert entries == data[cnt_entries : cnt_entries + p_num_entries]
            cnt_entries += p_num_entries

        assert cnt_entries == num_entries
