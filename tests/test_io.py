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

    def count_rows(csv: Path) -> int:
        """Count the number of rows of a CSV file.

        Parameters
        ----------
        csv : Path
            CSV file to count the number of rows of

        Returns
        -------
        int
            Number of rows of the file

        """
        with open(csv, "r") as f:
            result = sum(1 for row in f)

        return result

    for i in range(100):
        parent_dir = Path(tmpdir) / f"exp_{i}"
        parent_dir.mkdir(exist_ok=True)
        output_path = parent_dir / "output.csv"
        num_entries = random.randint(1800, 10000)
        limit = random.randint(1800, 2100)

        data = [ParsedMovie(str(uuid4()), 0, 1) for _ in range(num_entries)]
        write_csv(output_path, data, limit)

        outputs = glob(str(parent_dir / "*.csv"))
        num_outputs = len(outputs)

        cnt_entries = 0
        for p_ind, p in enumerate(sorted(outputs), 1):
            p_num_entries = count_rows(parent_dir / p) - 1
            if p_ind == num_outputs:
                assert p_num_entries <= limit
            else:
                assert p_num_entries == limit

            cnt_entries += p_num_entries

        assert cnt_entries == num_entries
