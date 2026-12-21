from pathlib import Path

import pandas as pd

from load import build_dim_date, find_missing_holiday_years, load_holidays

FIXTURES = Path(__file__).parent / "fixtures"


def _volume(*months):
    return pd.DataFrame({"year_month": pd.to_datetime(list(months))})


def test_dim_date_covers_every_day_of_loaded_months():
    holidays = load_holidays([FIXTURES / "holidays_2026.csv"])
    dates = build_dim_date(_volume("2026-10-01", "2026-11-01"), holidays)
    assert len(dates) == 31 + 30
    assert dates["date"].is_unique
    assert str(dates["date"].iloc[0]) == "2026-10-01"
    assert str(dates["date"].iloc[-1]) == "2026-11-30"


def test_dim_date_weekend_and_day_of_week():
    holidays = load_holidays([FIXTURES / "holidays_2026.csv"])
    dates = build_dim_date(_volume("2026-10-01"), holidays).set_index("date")
    sat = pd.Timestamp("2026-10-03").date()
    mon = pd.Timestamp("2026-10-05").date()
    assert dates.loc[sat, "day_of_week"] == 5 and dates.loc[sat, "is_weekend"]
    assert dates.loc[mon, "day_of_week"] == 0 and not dates.loc[mon, "is_weekend"]


def test_public_holidays_flagged():
    holidays = load_holidays([FIXTURES / "holidays_2026.csv"])
    dates = build_dim_date(_volume("2026-10-01", "2026-11-01"), holidays)
    flagged = {str(d) for d in dates.loc[dates["is_public_holiday"], "date"]}
    assert flagged == {"2026-10-08", "2026-11-09"}


def test_year_without_holiday_file_is_reported():
    holidays = load_holidays([FIXTURES / "holidays_2026.csv"])
    assert find_missing_holiday_years(_volume("2026-12-01", "2027-01-01"), holidays) == [2027]
    assert find_missing_holiday_years(_volume("2026-10-01"), holidays) == []
