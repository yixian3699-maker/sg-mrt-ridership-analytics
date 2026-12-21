"""
Loads data/processed/station_volume_clean.csv into the fact_station_volume
table in PostgreSQL. Upserts on the (year_month, station_code, day_type,
hour) unique key, so re-running this after a fresh clean.py is safe.

Also inserts a placeholder row (station_name = station_code) into dim_station
for any station code in the data that doesn't have one yet. Existing rows
are left alone. This is a safety net: it keeps the foreign key from blocking
a load if LTA adds a new station before the reference data is refreshed.
Real names, lines and coordinates come from load_station_reference.py, which
overwrites the placeholders.

Also fills dim_date with every calendar day in the months being loaded,
flagging public holidays from data/reference/PublicHolidaysfor<year>.csv
(one file per year).
LTA only reports monthly totals per day_type, so dim_date is what turns
those into per-day averages. Exits if a year in the data has no holidays
listed, rather than silently counting holidays as weekdays.

Run after clean.py.
"""

import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

PROCESSED_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
REFERENCE_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "reference"
CLEANED_FILE = PROCESSED_DATA_DIR / "station_volume_clean.csv"
PUBLIC_HOLIDAY_FILES = sorted(REFERENCE_DATA_DIR.glob("PublicHolidaysfor*.csv"))

UPSERT_STATION_VOLUME = text(
    """
    INSERT INTO fact_station_volume
        (year_month, station_code, day_type, hour, tap_in_volume, tap_out_volume)
    VALUES
        (:year_month, :station_code, :day_type, :hour, :tap_in_volume, :tap_out_volume)
    ON CONFLICT (year_month, station_code, day_type, hour)
    DO UPDATE SET
        tap_in_volume = EXCLUDED.tap_in_volume,
        tap_out_volume = EXCLUDED.tap_out_volume,
        loaded_at = now();
    """
)

UPSERT_PLACEHOLDER_STATION = text(
    """
    INSERT INTO dim_station (station_code, station_name)
    VALUES (:station_code, :station_code)
    ON CONFLICT (station_code) DO NOTHING;
    """
)


UPSERT_DATE = text(
    """
    INSERT INTO dim_date
        (date, year, month, day, day_of_week, is_weekend, is_public_holiday)
    VALUES
        (:date, :year, :month, :day, :day_of_week, :is_weekend, :is_public_holiday)
    ON CONFLICT (date) DO UPDATE SET is_public_holiday = EXCLUDED.is_public_holiday
    """
)

def load_holidays(files: list[Path]) -> pd.DataFrame:
    """Read and stack the per-year public holiday files (columns: date, day, holiday)."""
    return pd.concat([pd.read_csv(f, parse_dates=["date"]) for f in files], ignore_index=True)


def find_missing_holiday_years(df: pd.DataFrame, holidays: pd.DataFrame) -> list[int]:
    """Years present in the volume data that have no public holidays listed."""
    return sorted(int(y) for y in set(df["year_month"].dt.year) - set(holidays["date"].dt.year))


def build_dim_date(df: pd.DataFrame, holidays: pd.DataFrame) -> pd.DataFrame:
    """One dim_date row per calendar day covered by the data, so per-day
    averages can divide monthly totals by the real day count per day_type."""
    date_range = pd.date_range(df["year_month"].min(), df["year_month"].max() + pd.offsets.MonthEnd(0), freq="D")
    dates = pd.DataFrame({"date": date_range})
    dates["year"] = dates["date"].dt.year
    dates["month"] = dates["date"].dt.month
    dates["day"] = dates["date"].dt.day
    dates["day_of_week"] = dates["date"].dt.dayofweek  # 0 = Monday, matches schema
    dates["is_weekend"] = dates["day_of_week"] >= 5
    dates["is_public_holiday"] = dates["date"].isin(holidays["date"])
    dates["date"] = dates["date"].dt.date
    return dates


def main() -> None:
    if not CLEANED_FILE.exists():
        print(f"{CLEANED_FILE} not found. Run src/clean.py first.", file=sys.stderr)
        sys.exit(1)

    if not PUBLIC_HOLIDAY_FILES:
        print(f"No PublicHolidaysfor<year>.csv in {REFERENCE_DATA_DIR}. Needed to populate dim_date.", file=sys.stderr)
        sys.exit(1)

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(CLEANED_FILE, parse_dates=["year_month"])
    df["hour"] = df["hour"] if "hour" in df.columns else None

    # A year missing from the holiday file would silently count its public
    # holidays as weekdays, skewing every per-day average. Refuse to load.
    holidays = load_holidays(PUBLIC_HOLIDAY_FILES)
    missing_years = find_missing_holiday_years(df, holidays)
    if missing_years:
        print(
            f"No public holidays listed for {missing_years} in {REFERENCE_DATA_DIR}. "
            "Add PublicHolidaysfor<year>.csv from MOM (including observed days) before loading.",
            file=sys.stderr,
        )
        sys.exit(1)

    engine = create_engine(database_url)
    station_codes = df["station_code"].dropna().unique()

    dates = build_dim_date(df, holidays)

    with engine.begin() as conn:
        print(f"Ensuring {len(station_codes)} station codes exist in dim_station...")
        for code in station_codes:
            conn.execute(UPSERT_PLACEHOLDER_STATION, {"station_code": code})

        print(f"Upserting {len(df):,} rows into fact_station_volume...")
        records = df.to_dict(orient="records")
        for record in records:
            conn.execute(UPSERT_STATION_VOLUME, record)

        print(f"Upserting {len(dates):,} rows into dim_date...")
        for record in dates.to_dict(orient="records"):
            conn.execute(UPSERT_DATE, record)

    print("Done.")


if __name__ == "__main__":
    main()
