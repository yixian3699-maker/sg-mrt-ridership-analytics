"""
Runs the analysis queries and writes the charts used in reports/finding.md:

  04 + 05 -> interchange summary (console) and reports/weekday_hourly_tap_in.png
  08 + 10 -> month-by-month summary and month-to-month correlations (console)
  09      -> reports/net_flow_stability.png (does each station keep its group?)
  11      -> reports/directional_flow_scatter.png (where people live vs work)
             reports/station_typology_scatter.png (commuter vs leisure stations)

06 and 07 hold the single-month versions of the 11 measures. The scatters
plot each station's average over every loaded month (11), not one month.

Applies sql/views.sql first, so the queries always read the current views.
Run after src/load.py and src/load_station_reference.py.
"""

import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import NullFormatter, ScalarFormatter
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIR = PROJECT_ROOT / "sql" / "queries"
REPORTS_DIR = PROJECT_ROOT / "reports"
VIEWS_FILE = PROJECT_ROOT / "sql" / "views.sql"


def apply_views(engine) -> None:
    # Run through the raw DBAPI cursor: views.sql contains LIKE '%LRT', which
    # SQLAlchemy's parameter handling would otherwise read as a placeholder.
    raw = engine.raw_connection()
    try:
        raw.cursor().execute(VIEWS_FILE.read_text(encoding="utf-8"))
        raw.commit()
    finally:
        raw.close()


def run_query(engine, filename: str) -> pd.DataFrame:
    sql = (QUERIES_DIR / filename).read_text()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def latest_month(data: pd.DataFrame) -> pd.DataFrame:
    # 04-07 now return one row per group per month; charts show the latest one.
    return data[data["year_month"] == data["year_month"].max()]


def period_label(*months: pd.Series) -> str:
    # "Jun-Nov 2026" from one or more columns of month dates.
    dates = pd.to_datetime(pd.concat(months))
    first, last = dates.min(), dates.max()
    if first == last:
        return first.strftime("%b %Y")
    if first.year == last.year:
        return f"{first:%b}-{last:%b %Y}"
    return f"{first:%b %Y}-{last:%b %Y}"


def print_summary(engine) -> None:
    summary = run_query(engine, "04_interchange_vs_single.sql")
    pivoted = summary.pivot(index="year_month", columns="station_type",
                            values="avg_weekday_morning_tap_in").sort_index()
    print("Weekday morning (7-9am) tap-in volume, avg per station:")
    print(f"  {'month':<8} {'interchange':>12} {'single-line':>12} {'ratio':>6}")
    for month, row in pivoted.iterrows():
        ratio = row["interchange"] / row["single_line"]
        print(f"  {month:%Y-%m}  {row['interchange']:>12,.0f} {row['single_line']:>12,.0f} {ratio:>5.2f}x")


def print_stability(engine) -> None:
    monthly = run_query(engine, "08_monthly_summary.sql")
    print("Headline measures by month (08):")
    print(monthly.to_string(index=False))
    print()

    pairs = run_query(engine, "10_month_to_month_correlation.sql")
    print("Consecutive months compared (10):")
    print(pairs.to_string(index=False))
    print()

    stability = run_query(engine, "09_profile_stability.sql")
    n = len(stability)
    both = stability["direction_stable"] & stability["typology_stable"]
    print(f"Stations present in all {stability['months_present'].iloc[0]} months: {n}")
    for label, mask in [("same direction group", stability["direction_stable"]),
                        ("same typology group", stability["typology_stable"]),
                        ("both", both)]:
        print(f"  {label:<21}: {mask.sum()} ({mask.mean():.1%})")


def make_chart(engine) -> Path:
    hourly = latest_month(run_query(engine, "05_hourly_by_station_type.sql"))
    pivoted = hourly.pivot(index="hour", columns="station_type", values="avg_tap_in_volume")

    fig, ax = plt.subplots(figsize=(9, 5))
    pivoted.plot(ax=ax, marker="o")
    ax.set_title("Weekday tap-in volume by hour: interchange vs single-line stations, "
                 f"{period_label(hourly['year_month'])}")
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


def iqr_outlier(series: pd.Series) -> pd.Series:
    q1, q3 = series.quantile([0.25, 0.75])
    spread = 1.5 * (q3 - q1)
    return (series < q1 - spread) | (series > q3 + spread)


def make_direction_scatter(engine) -> Path:
    data = run_query(engine, "11_six_month_profile.sql")
    x, y = "am_flow", "pm_flow"

    fig, ax = plt.subplots(figsize=(10, 8))
    for is_lrt, label, color in [(False, "MRT", "tab:blue"), (True, "LRT", "tab:orange")]:
        group = data[data["is_lrt"] == is_lrt]
        ax.scatter(group[x], group[y], marker="x", color=color, label=label)

    ax.plot([-1, 1], [1, -1], color="grey", linestyle="--", linewidth=1, label="Perfect flip")
    ax.axhline(0, color="grey", linewidth=0.5)
    ax.axvline(0, color="grey", linewidth=0.5)
    corner = {"transform": ax.transAxes, "color": "grey", "fontsize": 9}
    ax.text(0.52, 0.02, "Arrive AM, leave PM:\nworkplaces", ha="left", va="bottom", **corner)
    ax.text(0.02, 0.98, "Leave AM, return PM:\nhomes", ha="left", va="top", **corner)
    ax.text(0.98, 0.98, "Arrive at both peaks:\ndestinations", ha="right", va="top", **corner)

    mrt = data[~data["is_lrt"]]
    labelled = pd.concat([
        mrt.nlargest(4, x),
        mrt.nsmallest(4, x),
        mrt[mrt["am_pm_imbalance"].abs() > 0.4],
    ]).drop_duplicates("station_code")
    # Hand-placed to stop neighbouring labels overlapping.
    nudges = {
        "Buangkok": (-4, 6, "right"),
        "Hume": (4, -10, "left"),
        "Shenton Way": (-6, 14, "right"),
        "Downtown": (-6, -2, "right"),
        "Labrador Park": (-6, -14, "right"),
        "Raffles Place": (-4, 4, "right"),
        "Somerset": (-4, 4, "right"),
    }
    for row in labelled.itertuples():
        dx, dy, align = nudges.get(row.station_name, (4, 4, "left"))
        ax.annotate(row.station_name, (getattr(row, x), getattr(row, y)),
                    xytext=(dx, dy), textcoords="offset points", ha=align, fontsize=7)

    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    fig.suptitle("9 in 10 stations reverse direction between the morning and evening peak",
                 fontsize=13)
    ax.set_title(f"Weekday net flow per station, average of monthly values, LTA DataMall, "
                 f"{period_label(data['first_month'], data['last_month'])}.\nLabelled: 4 most "
                 "job-centre, 4 most residential, and MRT stations off the flip line by > 0.4.",
                 fontsize=9, color="grey")
    ax.set_xlabel("Morning net flow, 7-10am ((out - in) / (out + in); + = arriving)")
    ax.set_ylabel("Evening net flow, 5-8pm (+ = arriving)")
    ax.legend(loc="lower left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    dest_path = REPORTS_DIR / "directional_flow_scatter.png"
    fig.savefig(dest_path, dpi=150)
    plt.close(fig)
    return dest_path


def make_typology_scatter(engine) -> Path:
    data = run_query(engine, "11_six_month_profile.sql")
    x, y = "peak_to_lull_ratio", "weekend_to_weekday_ratio"

    fig, ax = plt.subplots(figsize=(11, 7))
    for is_lrt, label, color in [(False, "MRT", "tab:blue"), (True, "LRT", "tab:orange")]:
        group = data[data["is_lrt"] == is_lrt]
        ax.scatter(group[x], group[y], marker="x", color=color, label=label)

    ax.axhline(1.0, color="grey", linestyle="--", linewidth=1)
    y_line = ax.get_yaxis_transform()
    ax.text(0.01, 1.03, "Busier on weekends", transform=y_line, ha="left", va="bottom", color="grey")
    ax.text(0.01, 0.97, "Busier on weekdays", transform=y_line, ha="left", va="top", color="grey")

    # LRT stations are left unlabelled: their volumes are small enough that
    # an extreme ratio can come from a few hundred taps.
    labelled = data[(iqr_outlier(data[x]) | iqr_outlier(data[y])) & ~data["is_lrt"]]
    # Hand-placed to stop neighbouring labels overlapping.
    nudges = {
        "Little India": (4, -10, "left"),
        "City Hall": (4, -10, "left"),
        "Downtown": (4, -10, "left"),
        "Raffles Place": (-4, 4, "right"),
        "Kent Ridge": (-4, 4, "right"),
    }
    for row in labelled.itertuples():
        dx, dy, align = nudges.get(row.station_name, (4, 4, "left"))
        ax.annotate(row.station_name, (getattr(row, x), getattr(row, y)),
                    xytext=(dx, dy), textcoords="offset points", ha=align, fontsize=7)

    ax.set_xscale("log")
    ax.set_xticks([2, 3, 4, 6, 8, 10, 15])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())

    fig.suptitle("Heartland stations cluster together; the outliers are where people work or play",
                 fontsize=13)
    ax.set_title("Weekday vs weekend taps per station, average of monthly values, LTA DataMall, "
                 f"{period_label(data['first_month'], data['last_month'])}. "
                 "Labelled: MRT stations beyond 1.5x IQR on either axis.",
                 fontsize=9, color="grey")
    ax.set_xlabel("Weekday peak hour ÷ quietest hour, 7am-9pm (log scale)")
    ax.set_ylabel("Weekend ÷ weekday daily traffic (1.0 = equal)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    dest_path = REPORTS_DIR / "station_typology_scatter.png"
    fig.savefig(dest_path, dpi=150)
    plt.close(fig)
    return dest_path


def make_stability_chart(engine) -> Path:
    data = run_query(engine, "09_profile_stability.sql")
    data = data.sort_values("am_flow_mean").reset_index(drop=True)
    n_months = data["months_present"].iloc[0]
    stable = data["direction_stable"]
    # A station that is residential one month and a job centre another would
    # contradict the whole measure; check rather than assume it never happens.
    crossed = (data["direction_by_month"].str.contains("residential")
               & data["direction_by_month"].str.contains("job_centre"))

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.axhspan(-0.3, 0.3, color="grey", alpha=0.1, linewidth=0)
    for cutoff in (-0.3, 0.3):
        ax.axhline(cutoff, color="grey", linestyle="--", linewidth=1)
    for is_stable, label, color in [(True, "Same group every month", "tab:blue"),
                                    (False, "Changed group at least once", "tab:red")]:
        group = data[stable == is_stable]
        ax.vlines(group.index, group["am_flow_min"], group["am_flow_max"],
                  color=color, linewidth=1.5, label=label)
        ax.scatter(group.index, group["am_flow_mean"], color=color, s=6, zorder=3)

    y_line = ax.get_yaxis_transform()
    ax.text(0.01, 0.31, "job centre", transform=y_line, color="grey", fontsize=9, va="bottom")
    ax.text(0.01, 0.29, "mixed", transform=y_line, color="grey", fontsize=9, va="top")
    ax.text(0.01, -0.31, "residential", transform=y_line, color="grey", fontsize=9, va="top")

    # Label the six widest swings: these are the stations worth explaining.
    # Alternate above and below the line so neighbouring labels don't collide.
    widest = (data["am_flow_max"] - data["am_flow_min"]).nlargest(6).index.sort_values()
    for i, idx in enumerate(widest):
        row = data.loc[idx]
        above = i % 2 == 0
        ax.annotate(row["station_name"], (idx, row["am_flow_max"] if above else row["am_flow_min"]),
                    xytext=(0, 6 if above else -6), textcoords="offset points",
                    ha="center", va="bottom" if above else "top", fontsize=7)

    headline = (f"{stable.sum()} of {len(data)} stations keep their morning direction group "
                f"in all {n_months} months")
    if not crossed.any():
        headline += "; none moves between residential and job centre"
    fig.suptitle(headline, fontsize=13)
    ax.set_title("Range of weekday morning net flow per station across months (line) and its "
                 f"average (dot), LTA DataMall, {period_label(data['first_month'], data['last_month'])}. "
                 "Stations sorted by average.", fontsize=9, color="grey")
    ax.set_xlabel(f"Station ({len(data)} with data in every month), most residential to most job-centre")
    ax.set_ylabel("Morning net flow, 7-10am (+ = arriving)")
    ax.set_xticks([])
    ax.set_xlim(-2, len(data) + 1)
    ax.set_ylim(-1, 1)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.93))
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    dest_path = REPORTS_DIR / "net_flow_stability.png"
    fig.savefig(dest_path, dpi=150)
    plt.close(fig)
    return dest_path


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    engine = create_engine(database_url)

    apply_views(engine)
    print_summary(engine)
    print()
    print_stability(engine)
    print()
    for chart in (make_chart, make_direction_scatter, make_typology_scatter, make_stability_chart):
        print(f"Chart saved to {chart(engine)}")


if __name__ == "__main__":
    main()
