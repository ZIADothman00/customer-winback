"""Incremental load: load only the weekly files that were not loaded before.

    python src/load_raw.py        every new week
    python src/load_raw.py 1      only the next new week
"""
import csv
import os
import sys
from pathlib import Path

import psycopg

INCOMING = Path(__file__).resolve().parents[1] / "data" / "incoming"
COLUMNS = ["invoice", "stock_code", "description", "quantity",
           "invoice_date", "unit_price", "customer_id", "country"]


def connect():
    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"], port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"], user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"])


def new_files(conn):
    """Files in the folder that are not in audit.loaded_files, oldest week first."""
    loaded = {name for (name,) in conn.execute("SELECT file_name FROM audit.loaded_files")}
    return [p for p in sorted(INCOMING.glob("sales_week_*.csv")) if p.name not in loaded]


def load(conn, path):
    """Load one file and remember it, in one transaction: both happen, or neither."""
    with conn.transaction(), path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        if next(reader) != COLUMNS:
            raise ValueError(f"Unexpected columns in {path.name}")
        rows = 0
        with conn.cursor().copy(
                f"COPY raw.sales ({', '.join(COLUMNS)}, source_file) FROM STDIN") as copy:
            for row in reader:
                copy.write_row([value or None for value in row] + [path.name])
                rows += 1
        conn.execute("INSERT INTO audit.loaded_files (file_name, row_count) VALUES (%s, %s)",
                     (path.name, rows))
    return rows


def load_new_files(limit=None):
    with connect() as conn:
        conn.autocommit = True       # each file gets its own transaction in load()
        files = new_files(conn)[:limit]
        for path in files:
            print(f"{path.name}: {load(conn, path)} rows")
    print(f"Loaded {len(files)} new files")


if __name__ == "__main__":
    load_new_files(int(sys.argv[1]) if len(sys.argv) > 1 else None)
