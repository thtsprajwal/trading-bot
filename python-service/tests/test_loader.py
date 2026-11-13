"""Loader tests. These must pass now (needs the CSVs in data/raw/)."""

import pandas as pd
import pytest

from data.loader import COLUMNS, DataValidationError, load_candles, roll_dates, validate

TIMEFRAMES = ["1D", "4H", "1H"]


@pytest.mark.parametrize("tf", TIMEFRAMES)  # runs this test once per timeframe
def test_columns_sorted_no_duplicates(tf):
    df = load_candles(tf)
    assert list(df.columns) == COLUMNS
    assert len(df) > 0
    assert df["time"].is_monotonic_increasing
    assert not df["time"].duplicated().any()
    assert list(df.index) == list(range(len(df)))


@pytest.mark.parametrize("tf", TIMEFRAMES)
def test_processed_cache_matches_raw(tf):
    fresh = load_candles(tf, rebuild=True)
    cached = load_candles(tf)
    pd.testing.assert_frame_equal(fresh, cached)


def test_daily_known_values():
    df = load_candles("1D").set_index("time")
    assert df.loc["2026-01-30", "close"] == 25670.00
    assert df.loc["2014-01-02", "open"] == 3575.75


def test_european_numbers_and_symbols():
    df = load_candles("1D")
    last = df.iloc[-1]
    assert last["symbol"] == "NQH26"
    assert last["open"] == 25998.50  # raw: "25.998,50"


def test_intraday_times_kept_naive():
    df = load_candles("4H")
    assert df["time"].dt.tz is None
    assert pd.Timestamp("2026-01-30 12:00") in set(df["time"])  # raw: "1/30/2026 12:00 PM"


def test_roll_dates():
    df = load_candles("1D")
    rolls = roll_dates(df)
    assert len(rolls) == df["symbol"].nunique() - 1  # assumes each contract appears once in a block
    assert (rolls["symbol"] != rolls["prev_symbol"]).all()


def test_bad_timeframe():
    with pytest.raises(ValueError):
        load_candles("5M")


# --- validate() catches bad data -------------------------------------------

def _good():
    return pd.DataFrame(
        {
            "time": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "open": [10.0, 11.0],
            "high": [12.0, 13.0],
            "low": [9.0, 10.0],
            "close": [11.0, 12.0],
            "volume": [100, 100],
            "symbol": ["NQH24", "NQH24"],
        }
    )


def test_validate_accepts_good_data():
    validate(_good())


@pytest.mark.parametrize(
    "breaker, message",
    [
        (lambda d: d.assign(time=[d.time[0], d.time[0]]), "share a timestamp"),
        (lambda d: d.iloc[::-1].reset_index(drop=True), "not sorted"),
        (lambda d: d.assign(close=[11.0, None]), "NaN"),
        (lambda d: d.assign(high=[10.5, 13.0]), "high < max"),
        (lambda d: d.assign(low=[10.5, 10.0]), "low > min"),
    ],
)
def test_validate_rejects_bad_data(breaker, message):
    with pytest.raises(DataValidationError, match=message):
        validate(breaker(_good()))
