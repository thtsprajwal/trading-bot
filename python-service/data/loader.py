"""The ONLY way the rest of the project gets market data.

    from data.loader import load_candles, roll_dates
    df = load_candles("1D")

First call for a timeframe parses the raw export in data/raw/ and caches a clean
copy in data/processed/NQ_<tf>.csv. Later calls read the cached copy (fast).
Every load is validated; bad data raises DataValidationError instead of silently
flowing into a backtest.

Raw format (see README): title line, ";" separator, European numbers
("25.998,50" == 25998.50), month-first dates, newest row first.
Timestamps are kept exactly as in the file (naive, no timezone conversion).
"""

from __future__ import annotations

import pandas as pd

from config import INSTRUMENT, PROCESSED_DIR, RAW_DIR

# timeframe -> (raw file name, date format in that file)
# Format codes: %m month, %d day, %Y 4-digit year, %I 12-hour, %M minute, %p AM/PM.
_RAW_FILES = {
    "1D": ("D_NQ.csv", "%m/%d/%Y"),
    "4H": ("4H_NQ.csv", "%m/%d/%Y %I:%M %p"),
    "1H": ("1H_NQ.csv", "%m/%d/%Y %I:%M %p"),
}

COLUMNS = ["time", "open", "high", "low", "close", "volume", "symbol"]


class DataValidationError(ValueError):
    """Raised when candle data breaks one of the sanity rules in validate()."""


def processed_path(timeframe: str):
    return PROCESSED_DIR / f"{INSTRUMENT['symbol']}_{timeframe}.csv"


def load_candles(timeframe: str, rebuild: bool = False) -> pd.DataFrame:
    """Return candles for "1D", "4H" or "1H", sorted oldest -> newest, index 0..n-1.

    Columns: time (datetime64, naive), open, high, low, close (float),
    volume (int), symbol (str, e.g. "NQH26").

    rebuild=True ignores the cached processed file and re-parses the raw CSV
    (use it after you replace a file in data/raw/).
    """
    _check_timeframe(timeframe)
    cached = processed_path(timeframe)

    if cached.exists() and not rebuild:
        df = pd.read_csv(cached, parse_dates=["time"], dtype={"symbol": str})
    else:
        df = _parse_raw(timeframe)
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        validate(df, timeframe)  # never cache bad data
        df.to_csv(cached, index=False)

    validate(df, timeframe)
    return df


def roll_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Rows where the futures contract changes (e.g. NQH25 -> NQM25).

    Returns those rows plus a `prev_symbol` column. The first row of df is never
    a roll (there is nothing before it).
    """
    prev = df["symbol"].shift(1)  # shift(1) = "value from the previous row"
    is_roll = prev.notna() & (df["symbol"] != prev)
    out = df.loc[is_roll].copy()
    out.insert(len(out.columns), "prev_symbol", prev[is_roll])
    return out


def validate(df: pd.DataFrame, label: str = "data") -> None:
    """Raise DataValidationError with a readable message if any rule fails.

    Rules: required columns present, no NaN, no duplicate timestamps, strictly
    sorted oldest -> newest, high >= max(open, close), low <= min(open, close).
    """
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"[{label}] missing columns: {missing}")

    if df[COLUMNS].isna().any().any():
        bad = df[df[COLUMNS].isna().any(axis=1)]
        raise DataValidationError(f"[{label}] {len(bad)} row(s) contain NaN:\n{bad.head()}")

    dupes = df[df["time"].duplicated(keep=False)]
    if not dupes.empty:
        raise DataValidationError(f"[{label}] {len(dupes)} row(s) share a timestamp:\n{dupes.head()}")

    if not df["time"].is_monotonic_increasing:
        raise DataValidationError(f"[{label}] rows are not sorted oldest -> newest")

    body_top = df[["open", "close"]].max(axis=1)
    bad = df[df["high"] < body_top]
    if not bad.empty:
        raise DataValidationError(f"[{label}] {len(bad)} row(s) with high < max(open, close):\n{bad.head()}")

    body_bottom = df[["open", "close"]].min(axis=1)
    bad = df[df["low"] > body_bottom]
    if not bad.empty:
        raise DataValidationError(f"[{label}] {len(bad)} row(s) with low > min(open, close):\n{bad.head()}")


# --- internals --------------------------------------------------------------

def _check_timeframe(timeframe: str) -> None:
    if timeframe not in _RAW_FILES:
        raise ValueError(f"timeframe must be one of {list(_RAW_FILES)}, got {timeframe!r}")


def _parse_raw(timeframe: str) -> pd.DataFrame:
    filename, date_format = _RAW_FILES[timeframe]
    path = RAW_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Raw file not found: {path} (put the CSV export in {RAW_DIR})")

    raw = pd.read_csv(
        path,
        sep=";",
        skiprows=1,  # line 1 is the "Time Series;NQH26;;;;;" title
        thousands=".",  # European numbers: "25.998,50"
        decimal=",",
        dtype={"Symbol": str},
    )

    df = pd.DataFrame(
        {
            "time": pd.to_datetime(raw["Date"].str.strip(), format=date_format),
            "open": raw["Open"].astype(float),
            "high": raw["High"].astype(float),
            "low": raw["Low"].astype(float),
            "close": raw["Close"].astype(float),
            "volume": raw["Volume"].astype("int64"),
            "symbol": raw["Symbol"].str.strip(),
        }
    )
    # File is newest-first; flip it. Stable sort keeps original order on ties
    # so duplicates are still visible to validate().
    return df.sort_values("time", kind="stable").reset_index(drop=True)
