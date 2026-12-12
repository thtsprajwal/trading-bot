"""Breakout strategy tests, using tiny hand-made candle tables.

Rule being tested (from strategies/breakout.py):
    "buy" if the last close > the highest high of the previous 20 candles
    (NOT counting the last candle itself). None if fewer than 21 candles.
"""

import pandas as pd

from strategies.breakout import LOOKBACK, signal


def make_candles(rows):
    """rows = list of (open, high, low, close). One candle per day from 2024-01-01.

    Same columns as data.loader.load_candles returns.
    """
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    df.insert(0, "time", pd.date_range("2024-01-01", periods=len(df), freq="D"))
    df["volume"] = 1000
    df["symbol"] = "TEST"
    return df


# A flat, boring candle whose high is exactly 100.
# 20 of these form the "previous 20 highs", so their max is 100.
FLAT = (99, 100, 98, 99)


def test_not_enough_candles_returns_none():
    # Only 20 candles. The strategy needs 21: the 20 "previous" ones plus the
    # current one to compare against. With 20 there is no full lookback window,
    # so it must say None rather than guess.
    candles = make_candles([FLAT] * LOOKBACK)
    assert len(candles) == 20
    assert signal(candles) is None


def test_close_above_previous_highs_buys():
    # 20 candles with high 100, then a last candle closing at 105.
    # Highest previous high = 100, and 105 > 100 -> breakout -> "buy".
    candles = make_candles([FLAT] * LOOKBACK + [(100, 106, 99, 105)])
    assert signal(candles) == "buy"


def test_close_equal_to_previous_high_returns_none():
    # Last close is exactly 100, the same as the highest previous high.
    # The rule is STRICTLY greater (>), so touching the level is not a breakout.
    candles = make_candles([FLAT] * LOOKBACK + [(99, 101, 98, 100)])
    assert signal(candles) is None


def test_last_candle_own_high_is_ignored():
    # The last candle spikes to a high of 500 but closes at 99.
    # Only the CLOSE of the last candle matters, and it's compared to the
    # previous 20 highs (max 100), not to its own high. 99 > 100 is false -> None.
    # An intraday spike that falls back below the level is not a breakout.
    candles = make_candles([FLAT] * LOOKBACK + [(99, 500, 98, 99)])
    assert signal(candles) is None


def test_last_candle_high_not_in_lookback_window():
    # Stronger version of the test above: this one actually FAILS if the code
    # wrongly includes the last candle in the "previous 20 highs".
    # Last candle: high 500, close 105.
    #   Correct window  = candles 0..19 -> max high 100 -> 105 > 100   -> "buy"
    #   Buggy window    = candles 1..20 -> max high 500 -> 105 > 500 false -> None
    # (In the test above, close 99 gives None either way, so it can't tell them apart.)
    candles = make_candles([FLAT] * LOOKBACK + [(100, 500, 99, 105)])
    assert signal(candles) == "buy"
