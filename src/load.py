"""
Loads data/processed/station_volume_clean.csv into the fact_station_volume
table in PostgreSQL. Upserts on the (year_month, station_code, day_type,
hour) unique key, so re-running this after a fresh clean.py is safe.

Also does a lightweight upsert into dim_station for any station codes
that show up in the data but aren't in dim_station yet, with placeholder
names, so the foreign key never blocks a load. Fill in real station
names/lines/coordinates later, this is only meant to keep the pipeline
unblocked in week 1.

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
CLEANED_FILE = PROCESSED_DATA_DIR / "station_volume_clean.csv"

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


def main() -> None:
    if not CLEANED_FILE.exists():
        print(f"{CLEANED_FILE} not found. Run src/clean.py first.", file=sys.stderr)
        sys.exit(1)

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(CLEANED_FILE, parse_dates=["year_month"])
    df["hour"] = df["hour"] if "hour" in df.columns else None

    engine = create_engine(database_url)
    station_codes = df["station_code"].dropna().unique()

    with engine.begin() as conn:
        print(f"Ensuring {len(station_codes)} station codes exist in dim_station...")
        for code in station_codes:
            conn.execute(UPSERT_PLACEHOLDER_STATION, {"station_code": code})

        print(f"Upserting {len(df):,} rows into fact_station_volume...")
        records = df.to_dict(orient="records")
        for record in records:
            conn.execute(UPSERT_STATION_VOLUME, record)

    print("Done.")


if __name__ == "__main__":
    main()
