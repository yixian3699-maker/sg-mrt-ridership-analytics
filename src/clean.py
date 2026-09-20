"""
Cleans raw Passenger Volume by Train Stations CSVs from data/raw/ and
writes standardised, load-ready files to data/processed/.

LTA's raw CSV columns (subject to occasional renaming by LTA, hence the
defensive renaming below) are typically:
    YEAR_MONTH, DAY_TYPE, TIME_PER_HOUR, PT_TYPE, PT_CODE,
    TOTAL_TAP_IN_VOLUME, TOTAL_TAP_OUT_VOLUME

PT_TYPE distinguishes bus stops from train stations in some LTA exports;
we filter to train stations only. PT_CODE is the station code used to
join against dim_station in the database.

Run after ingest.py has populated data/raw/ with at least one month's CSV.
"""

import sys
from pathlib import Path

import pandas as pd

RAW_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

# Map LTA's column names (however they show up) to our standard schema.
# Kept as a dict so a future LTA renaming is a one-line fix, not a rewrite.
COLUMN_MAP = {
    "YEAR_MONTH": "year_month",
    "DAY_TYPE": "day_type",
    "TIME_PER_HOUR": "hour",
    "PT_TYPE": "pt_type",
    "PT_CODE": "station_code",
    "TOTAL_TAP_IN_VOLUME": "tap_in_volume",
    "TOTAL_TAP_OUT_VOLUME": "tap_out_volume",
}


def clean_one_file(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)

    missing = set(COLUMN_MAP) - set(df.columns)
    if missing:
        raise ValueError(
            f"{path.name} is missing expected columns {missing}. "
            "LTA may have changed the CSV format, check COLUMN_MAP."
        )

    df = df.rename(columns=COLUMN_MAP)

    # Keep train stations only, if the file mixes bus and train PT_TYPE values.
    if "pt_type" in df.columns and df["pt_type"].nunique() > 1:
        before = len(df)
        df = df[df["pt_type"].str.upper().str.contains("TRAIN", na=False)]
        print(f"  filtered {before - len(df)} non-train rows out of {before}")

    # year_month from LTA is usually 'YYYY-MM'; normalise to the first of the month.
    df["year_month"] = pd.to_datetime(df["year_month"], format="%Y-%m", errors="coerce")

    # Drop rows we can't make sense of rather than silently loading bad data.
    before = len(df)
    df = df.dropna(subset=["year_month", "station_code", "tap_in_volume", "tap_out_volume"])
    dropped = before - len(df)
    if dropped:
        print(f"  dropped {dropped} rows with missing required fields")

    df["station_code"] = df["station_code"].str.strip().str.upper()
    df["day_type"] = df["day_type"].str.strip().str.upper()

    keep_cols = ["year_month", "station_code", "day_type", "hour", "tap_in_volume", "tap_out_volume"]
    return df[[c for c in keep_cols if c in df.columns]]


def main() -> None:
    raw_files = sorted(RAW_DATA_DIR.glob("pv_train_*.csv"))
    if not raw_files:
        print(f"No raw files found in {RAW_DATA_DIR}. Run src/ingest.py first.", file=sys.stderr)
        sys.exit(1)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    frames = []
    for path in raw_files:
        print(f"Cleaning {path.name}...")
        frames.append(clean_one_file(path))

    combined = pd.concat(frames, ignore_index=True).drop_duplicates()
    dest_path = PROCESSED_DATA_DIR / "station_volume_clean.csv"
    combined.to_csv(dest_path, index=False)

    print(f"Done. {len(combined):,} rows written to {dest_path}")


if __name__ == "__main__":
    main()
