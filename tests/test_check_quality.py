import calendar

import pytest
from sqlalchemy import create_engine, text

from check_quality import run_checks


@pytest.fixture
def conn():
    """In-memory SQLite stand-in for the warehouse tables the checks read."""
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        c.execute(text("CREATE TABLE dim_station (station_code TEXT PRIMARY KEY)"))
        c.execute(text("CREATE TABLE dim_date (date TEXT, year INT, month INT)"))
        c.execute(text(
            "CREATE TABLE fact_station_volume (year_month TEXT, station_code TEXT, "
            "day_type TEXT, hour INT, tap_in_volume INT, tap_out_volume INT)"
        ))
        c.execute(text("INSERT INTO dim_station VALUES ('NS1')"))
        for d in range(1, calendar.monthrange(2026, 10)[1] + 1):
            c.execute(text("INSERT INTO dim_date VALUES (:d, 2026, 10)"), {"d": f"2026-10-{d:02d}"})
        c.execute(text("INSERT INTO fact_station_volume VALUES ('2026-10-01','NS1','WEEKDAY',8,10,20)"))
    with engine.connect() as c:
        yield c


def _insert_fact(conn, code="NS1", hour=9, tin=1, tout=1):
    conn.execute(
        text("INSERT INTO fact_station_volume VALUES ('2026-10-01', :c, 'WEEKDAY', :h, :i, :o)"),
        {"c": code, "h": hour, "i": tin, "o": tout},
    )


def test_clean_data_passes(conn):
    assert run_checks(conn) == []


def test_negative_volume_fails(conn):
    _insert_fact(conn, tin=-5)
    assert any("negative" in f for f in run_checks(conn))


def test_unknown_station_fails(conn):
    _insert_fact(conn, code="ZZ9")
    assert any("dim_station" in f for f in run_checks(conn))


def test_bad_hour_fails(conn):
    _insert_fact(conn, hour=24)
    assert any("0-23" in f for f in run_checks(conn))


def test_duplicate_key_fails(conn):
    _insert_fact(conn, hour=8)  # same key as the seed row
    assert any("duplicate" in f for f in run_checks(conn))


def test_incomplete_dim_date_fails(conn):
    conn.execute(text("DELETE FROM dim_date WHERE date = '2026-10-31'"))
    assert any("dim_date coverage" in f for f in run_checks(conn))


def test_empty_fact_table_fails(conn):
    conn.execute(text("DELETE FROM fact_station_volume"))
    assert any("empty" in f for f in run_checks(conn))
