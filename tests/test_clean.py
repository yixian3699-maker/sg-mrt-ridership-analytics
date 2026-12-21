from pathlib import Path

import pandas as pd
import pytest

from clean import clean_one_file

FIXTURES = Path(__file__).parent / "fixtures"


def test_non_train_rows_filtered():
    df = clean_one_file(FIXTURES / "raw_mixed.csv")
    assert "12345" not in set(df["station_code"])


def test_rows_missing_required_fields_dropped():
    df = clean_one_file(FIXTURES / "raw_mixed.csv")
    # kept: NS1 and EW14. dropped: BUS, missing tap-in, missing code, bad month.
    assert len(df) == 2
    assert df[["year_month", "station_code", "tap_in_volume", "tap_out_volume"]].notna().all().all()


def test_columns_and_types():
    df = clean_one_file(FIXTURES / "raw_mixed.csv")
    assert list(df.columns) == [
        "year_month", "station_code", "day_type", "hour", "tap_in_volume", "tap_out_volume",
    ]
    assert pd.api.types.is_datetime64_any_dtype(df["year_month"])
    assert (df["year_month"] == pd.Timestamp("2026-10-01")).all()


def test_station_code_and_day_type_normalised():
    df = clean_one_file(FIXTURES / "raw_mixed.csv")
    assert "NS1" in set(df["station_code"])  # ' ns1 ' stripped and upper-cased
    assert set(df["day_type"]) == {"WEEKDAY", "WEEKENDS/HOLIDAY"}


def test_missing_expected_columns_raises():
    with pytest.raises(ValueError, match="missing expected columns"):
        clean_one_file(FIXTURES / "raw_bad_columns.csv")
