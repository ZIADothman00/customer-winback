"""Tests run in their own database (winback_pytest), never in the real one."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from load_raw import connect
from run_pipeline import SQL

TEST_DB = "winback_pytest"


@pytest.fixture
def db(monkeypatch):
    """A new database with empty raw tables for each test, dropped at the end."""
    assert os.environ["POSTGRES_DB"] != TEST_DB
    admin = connect()
    admin.autocommit = True          # CREATE DATABASE cannot run in a transaction
    admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    admin.execute(f"CREATE DATABASE {TEST_DB}")
    monkeypatch.setenv("POSTGRES_DB", TEST_DB)
    conn = connect()
    conn.autocommit = True
    for path in sorted((SQL / "init").glob("*.sql")):
        conn.execute(path.read_text(encoding="utf-8"))
    yield conn
    conn.close()
    admin.execute(f"DROP DATABASE {TEST_DB}")
    admin.close()
