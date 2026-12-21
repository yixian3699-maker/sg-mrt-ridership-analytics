"""
Post-load data-quality checks against the PostgreSQL warehouse.

Run after load.py. Each check counts offending rows (or months); any
non-zero count is a failure. Exits with status 1 and a message per failed
check, so it can gate a pipeline or CI job.

Checks:
  - fact_station_volume has rows, and every month in it has rows
  - no negative tap-in/tap-out volumes
  - every fact station_code exists in dim_station
  - hour is within 0-23 (NULL allowed, the schema permits it)
  - no duplicate (year_month, station_code, day_type, hour) keys
  - every month in the fact table has a full set of dim_date days
"""

import calendar
import os
import sys
from datetime import date

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

# name -> SQL returning one number: how many rows violate the rule.
ROW_CHECKS = {
    "no negative volumes": """
        SELECT COUNT(*) FROM fact_station_volume
        WHERE tap_in_volume < 0 OR tap_out_volume < 0
    """,
    "every fact station_code is in dim_station": """
        SELECT COUNT(*) FROM fact_station_volume f
        LEFT JOIN dim_station s ON s.station_code = f.station_code
        WHERE s.station_code IS NULL
    """,
    "hour is within 0-23": """
        SELECT COUNT(*) FROM fact_station_volume
        WHERE hour IS NOT NULL AND (hour < 0 OR hour > 23)
    """,
    "no duplicate (year_month, station_code, day_type, hour) keys": """
        SELECT COUNT(*) FROM (
            SELECT 1 FROM fact_station_volume
            GROUP BY year_month, station_code, day_type, hour
            HAVING COUNT(*) > 1
        ) dup
    """,
}


def _to_date(value) -> date:
    return value if isinstance(value, date) else date.fromisoformat(str(value)[:10])


def run_checks(conn) -> list[str]:
    """Run every check on an open connection. Returns failure messages (empty = all passed)."""
    failures = []

    month_counts = conn.execute(
        text("SELECT year_month, COUNT(*) FROM fact_station_volume GROUP BY year_month ORDER BY year_month")
    ).fetchall()
    if not month_counts:
        failures.append("fact_station_volume is empty")
    for month, n in month_counts:
        if n == 0:
            failures.append(f"no rows for month {month}")

    for name, sql in ROW_CHECKS.items():
        bad = conn.execute(text(sql)).scalar()
        if bad:
            failures.append(f"{name}: {bad} violating row(s)")

    for month, _ in month_counts:
        m = _to_date(month)
        expected = calendar.monthrange(m.year, m.month)[1]
        found = conn.execute(
            text("SELECT COUNT(*) FROM dim_date WHERE year = :y AND month = :m"),
            {"y": m.year, "m": m.month},
        ).scalar()
        if found != expected:
            failures.append(
                f"dim_date coverage for {m:%Y-%m}: {found} of {expected} days present"
            )

    return failures


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    engine = create_engine(database_url)
    with engine.connect() as conn:
        failures = run_checks(conn)

    if failures:
        print(f"Data quality checks FAILED ({len(failures)}):", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        sys.exit(1)

    print(f"All data quality checks passed ({len(ROW_CHECKS) + 2} checks).")


if __name__ == "__main__":
    main()
