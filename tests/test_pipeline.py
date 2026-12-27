from datetime import date, timedelta

import pytest

import load_raw
import run_pipeline

MONDAY = date(2011, 9, 5)
HEADER = ",".join(load_raw.COLUMNS)


def sale(db, invoice, day, customer="1", quantity=10, price="5", code="85048", time="10:00:00"):
    db.execute("INSERT INTO raw.sales VALUES (%s, %s, 'MUG', %s, %s, %s, %s, 'United Kingdom', 'test')",
               (invoice, code, str(quantity), f"{day} {time}", price, customer))


def orders(db, days_ago, customer="1"):
    """One order on each of these days before MONDAY."""
    for n in days_ago:
        sale(db, f"{customer}-{n}", MONDAY - timedelta(days=n), customer)


def call_list(db):
    return [row[0] for row in db.execute("SELECT customer_id FROM mart.winback_list_for(%s)", (MONDAY,))]


def reasons(db):
    return dict(db.execute("SELECT invoice, reject_reason FROM staging.checked_sales").fetchall())


def test_only_new_weeks_are_loaded(db, tmp_path, monkeypatch):
    monkeypatch.setattr(load_raw, "INCOMING", tmp_path)
    row = "1,85048,MUG,2,2011-01-04 10:00:00,5,7,France"
    (tmp_path / "sales_week_2011-01-03.csv").write_text(f"{HEADER}\n{row}\n", encoding="utf-8")
    load_raw.load_new_files()
    (tmp_path / "sales_week_2011-01-10.csv").write_text(f"{HEADER}\n{row}\n{row}\n", encoding="utf-8")
    load_raw.load_new_files()
    load_raw.load_new_files()
    assert db.execute("SELECT row_count FROM audit.loaded_files ORDER BY file_name").fetchall() == [(1,), (2,)]
    assert db.execute("SELECT COUNT(*) FROM raw.sales").fetchone() == (3,)


def test_a_broken_file_leaves_nothing_behind(db, tmp_path, monkeypatch):
    monkeypatch.setattr(load_raw, "INCOMING", tmp_path)
    (tmp_path / "sales_week_2011-01-03.csv").write_text(
        f"{HEADER}\n1,85048,MUG,2,2011-01-04 10:00:00,5,7,France\nbroken,row\n", encoding="utf-8")
    with pytest.raises(Exception):
        load_raw.load_new_files()
    assert db.execute("SELECT COUNT(*) FROM raw.sales").fetchone() == (0,)
    assert db.execute("SELECT COUNT(*) FROM audit.loaded_files").fetchone() == (0,)


def test_each_bad_row_gets_a_reason(db):
    sale(db, "good", "2011-01-04")
    sale(db, "postage", "2011-01-04", code="POST")
    sale(db, "free", "2011-01-04", price="0")
    sale(db, "nobody", "2011-01-04", customer=None)
    run_pipeline.rebuild(db)
    assert reasons(db) == {"good": None, "postage": "not a product",
                           "free": "bad price or quantity", "nobody": "no customer"}


def test_an_order_cancelled_within_an_hour_is_not_a_purchase(db):
    sale(db, "mistake", "2011-01-04", quantity=80995, time="09:15:00")
    sale(db, "Cmistake", "2011-01-04", quantity=-80995, time="09:27:00")
    sale(db, "real", "2011-01-05", quantity=5)
    sale(db, "Creal", "2011-01-07", quantity=-5)
    run_pipeline.rebuild(db)
    assert reasons(db) == {"mistake": "cancelled within 1 hour", "Cmistake": "cancelled",
                           "real": None, "Creal": "cancelled"}


@pytest.mark.parametrize("days_ago, on_list", [
    ([80, 60, 40], False),      # usual gap 20, away 40: exactly double, not more
    ([90, 70, 50], True),       # usual gap 20, away 50
    ([170, 110, 50], False),    # usual gap 60, away 50: normal for this customer
    ([45, 35, 25], False),      # more than double, but away less than 30 days
    ([250, 220, 190], False),   # away more than 180 days: already lost
    ([80, 50], False),          # only two orders: no habit to compare with
])
def test_who_is_on_the_list(db, days_ago, on_list):
    orders(db, days_ago)
    run_pipeline.rebuild(db)
    assert call_list(db) == ([1] if on_list else [])


def test_the_list_never_sees_the_future(db):
    orders(db, [90, 70, 50, 0, -10])     # came back on the list date and 10 days later
    run_pipeline.rebuild(db)
    assert call_list(db) == [1]
