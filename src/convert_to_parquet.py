"""Convert the raw competition CSVs to Parquet (one-time setup).

Usage: python src/convert_to_parquet.py
"""
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
# Overridable so the same code runs on Kaggle (raw = /kaggle/input/..., out = /kaggle/working/...)
RAW = Path(os.environ.get("BDB_RAW_DIR", ROOT / "data" / "raw" / "nfl-big-data-bowl-2027"))
OUT = Path(os.environ.get("BDB_PARQUET_DIR", ROOT / "data" / "parquet"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for csv in sorted(RAW.glob("*.csv")):
        dest = OUT / f"{csv.stem}.parquet"
        # Missing values are written as the literal "NA"; without nullstr, numeric
        # columns containing NA get inferred as VARCHAR. sample_size=-1 scans the
        # whole file so sparse columns get the right type.
        con.execute(
            f"""
            COPY (SELECT * FROM read_csv_auto('{csv.as_posix()}', sample_size=-1, nullstr=['NA', '']))
            TO '{dest.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
        )
        n = con.execute(f"SELECT COUNT(*) FROM '{dest.as_posix()}'").fetchone()[0]
        print(f"{csv.name:32s} -> {dest.name:36s} {n:>10,} rows  {dest.stat().st_size / 2**20:7.1f} MiB")


if __name__ == "__main__":
    main()
