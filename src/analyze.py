"""
Runs the Day 3 analysis queries against the database and produces the
headline chart for the "interchange vs single-line" finding.

Reads sql/queries/04_interchange_vs_single.sql for the summary numbers
(printed to the console) and sql/queries/05_hourly_by_station_type.sql for
the hourly breakdown that becomes reports/weekday_hourly_tap_in.png.

Run after src/load.py has populated fact_station_volume.
"""

import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIR = PROJECT_ROOT / "sql" / "queries"
REPORTS_DIR = PROJECT_ROOT / "reports"


def run_query(engine, filename: str) -> pd.DataFrame:
    sql = (QUERIES_DIR / filename).read_text()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def print_summary(engine) -> None:
    summary = run_query(engine, "04_interchange_vs_single.sql")
    interchange = summary[summary["station_type"] == "interchange"].iloc[0]
    single_line = summary[summary["station_type"] == "single_line"].iloc[0]

    ratio = interchange["avg_weekday_morning_tap_in"] / single_line["avg_weekday_morning_tap_in"]
    print("Weekday morning (7-9am) tap-in volume, avg per station:")
    print(f"  interchange : {interchange['avg_weekday_morning_tap_in']:,.0f}")
    print(f"  single-line : {single_line['avg_weekday_morning_tap_in']:,.0f}")
    print(f"  ratio       : {ratio:.2f}x")


def make_chart(engine) -> Path:
    hourly = run_query(engine, "05_hourly_by_station_type.sql")
    pivoted = hourly.pivot(index="hour", columns="station_type", values="avg_tap_in_volume")

    fig, ax = plt.subplots(figsize=(9, 5))
    pivoted.plot(ax=ax, marker="o")
    ax.set_title("Weekday tap-in volume by hour: interchange vs single-line stations")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Avg tap-in volume per station")
    ax.legend(title="Station type")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    dest_path = REPORTS_DIR / "weekday_hourly_tap_in.png"
    fig.savefig(dest_path, dpi=150)
    plt.close(fig)
    return dest_path


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    engine = create_engine(database_url)

    print_summary(engine)
    chart_path = make_chart(engine)
    print(f"\nChart saved to {chart_path}")


if __name__ == "__main__":
    main()
