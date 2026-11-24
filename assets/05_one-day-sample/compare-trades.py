"""Compare the canonical trade-row multisets of two Komachi JST files.

Reproduces: assets/05_one-day-sample/draft.md, with the two trade files stored in separate roots.
"""
import argparse
from pathlib import Path

import duckdb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("download", type=Path)
    parser.add_argument("official_import", type=Path)
    args = parser.parse_args()
    with duckdb.connect() as db:
        for name, path in (("download", args.download), ("official", args.official_import)):
            db.read_parquet(str(path)).project("ts, side, price, size").create_view(name)
        result = db.execute("""
            SELECT (SELECT count(*) FROM download) AS download_rows,
                   (SELECT count(*) FROM official) AS official_rows,
                   (SELECT count(*) FROM (FROM download EXCEPT ALL FROM official)) AS only_download,
                   (SELECT count(*) FROM (FROM official EXCEPT ALL FROM download)) AS only_official
        """)
        print(*(field[0] for field in result.description), sep="\t")
        print(*result.fetchone(), sep="\t")


if __name__ == "__main__":
    main()
