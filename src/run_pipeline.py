"""Load the new weeks, then rebuild every table after raw and check the result.

    python src/run_pipeline.py
"""
from pathlib import Path

from load_raw import connect, load_new_files

SQL = Path(__file__).resolve().parents[1] / "sql"

# Each query returns rows only when something is wrong.
CHECKS = {
    "every raw row is in checked_sales":
        "SELECT 1 WHERE (SELECT COUNT(*) FROM raw.sales) <> (SELECT COUNT(*) FROM staging.checked_sales)",
    "revenue is the same in staging and core":
        "SELECT 1 WHERE (SELECT SUM(revenue) FROM staging.sales) "
        "IS DISTINCT FROM (SELECT SUM(revenue) FROM core.fact_orders)",
    "a customer is on a week's list only once":
        "SELECT list_date, customer_id FROM mart.winback_list GROUP BY 1, 2 HAVING COUNT(*) > 1",
}


def rebuild(conn):
    """Run in one transaction: reports see the old tables until the new ones are ready."""
    conn.execute("DROP SCHEMA staging, core, mart CASCADE")
    conn.execute("CREATE SCHEMA staging; CREATE SCHEMA core; CREATE SCHEMA mart")
    for path in sorted(SQL.glob("*.sql")):
        conn.execute(path.read_text(encoding="utf-8"))
        print(f"done: {path.name}")
    for name, query in CHECKS.items():
        if conn.execute(query).fetchone():
            raise ValueError(f"Check failed: {name}")
        print(f"check passed: {name}")


def main():
    load_new_files()
    with connect() as conn:
        rebuild(conn)


if __name__ == "__main__":
    main()
