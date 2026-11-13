"""Hand-checked engine tests. Fail (NotImplementedError) until you implement backtester/engine.py.

Every number below can be verified with a pencil.
"""

import pandas as pd
import pytest

from backtester.engine import run


def make_candles(rows):
    """rows = list of (open, high, low, close). One candle per day from 2024-01-01."""
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    df.insert(0, "time", pd.date_range("2024-01-01", periods=len(df), freq="D"))
    df["volume"] = 1000
    df["symbol"] = "TEST"
    return df


def buy_on_third_candle(candles):
    """Dummy strategy: 'buy' only when it sees exactly 3 candles (i.e. at i = 2)."""
    return "buy" if len(candles) == 3 else None


# Candles 0..3 are shared by every case.
#   i  open  high  low  close
#   0   98    99    97    98
#   1   98   100    97    99
#   2   99   101    98   100   <- strategy sees candles[:3] -> "buy"
#   3  100   104    99   103   <- entry at THIS open = 100
#
# entry  = 100
# stop   = 100 * (1 - 5/100)  = 95
# target = 100 * (1 + 10/100) = 110
# Candle 3 touches neither (low 99 > 95, high 104 < 110), so it doesn't matter
# whether your engine checks exits on the entry candle.
#
# Float note: 100 * 1.1 == 110.00000000000001 in Python (same as JS).
# That's why the target candles below use high 111, not exactly 110,
# and why prices are compared with pytest.approx.
SETUP = [
    (98, 99, 97, 98),
    (98, 100, 97, 99),
    (99, 101, 98, 100),
    (100, 104, 99, 103),
]


def test_target_hit():
    #   4  103   111   102   109   <- high 111 >= 110 -> exit at target 110
    #   5  109   110   107   108   <- already flat; strategy says None
    candles = make_candles(SETUP + [(103, 111, 102, 109), (109, 110, 107, 108)])
    trades = run(candles, buy_on_third_candle, stop_pct=5.0, target_pct=10.0)

    # pnl_points = 110 - 100 = 10
    # pnl_pct    = 10 / 100 * 100 = 10%
    # r_multiple = 10 / (100 - 95) = 2.0
    assert len(trades) == 1
    t = trades[0]
    assert t["entry_time"] == candles["time"][3]
    assert t["entry_price"] == pytest.approx(100)
    assert t["stop"] == pytest.approx(95)
    assert t["target"] == pytest.approx(110)
    assert t["exit_time"] == candles["time"][4]
    assert t["exit_price"] == pytest.approx(110)
    assert t["exit_reason"] == "target"
    assert t["pnl_points"] == pytest.approx(10)
    assert t["pnl_pct"] == pytest.approx(10)
    assert t["r_multiple"] == pytest.approx(2.0)


def test_stop_and_target_same_candle_assumes_stop():
    #   4  103   111    94   100   <- high 111 >= 110 AND low 94 <= 95 -> assume stop
    #   5  100   102    99   101
    # Opens at 103 (above stop), so exit at the stop price 95.
    candles = make_candles(SETUP + [(103, 111, 94, 100), (100, 102, 99, 101)])
    trades = run(candles, buy_on_third_candle, stop_pct=5.0, target_pct=10.0)

    # pnl_points = 95 - 100 = -5 ; r_multiple = -5 / 5 = -1.0
    assert len(trades) == 1
    t = trades[0]
    assert t["exit_time"] == candles["time"][4]
    assert t["exit_reason"] == "stop"
    assert t["exit_price"] == pytest.approx(95)
    assert t["pnl_points"] == pytest.approx(-5)
    assert t["r_multiple"] == pytest.approx(-1.0)


# --- extra cases for the other two fill rules -------------------------------

def test_gap_through_stop_exits_at_open():
    #   4   92    93    90    91   <- opens at 92, already below stop 95 -> exit at 92, not 95
    #   5   91    92    90    91
    candles = make_candles(SETUP + [(92, 93, 90, 91), (91, 92, 90, 91)])
    trades = run(candles, buy_on_third_candle, stop_pct=5.0, target_pct=10.0)

    # pnl_points = 92 - 100 = -8 ; r_multiple = -8 / 5 = -1.6
    assert len(trades) == 1
    t = trades[0]
    assert t["exit_reason"] == "stop"
    assert t["exit_price"] == pytest.approx(92)
    assert t["r_multiple"] == pytest.approx(-1.6)


def test_open_trade_closes_at_end_of_data():
    #   4  103   106   101   105
    #   5  105   107   104   106   <- last candle, still in trade -> exit at close 106
    candles = make_candles(SETUP + [(103, 106, 101, 105), (105, 107, 104, 106)])
    trades = run(candles, buy_on_third_candle, stop_pct=5.0, target_pct=10.0)

    # pnl_points = 106 - 100 = 6 ; r_multiple = 6 / 5 = 1.2
    assert len(trades) == 1
    t = trades[0]
    assert t["exit_reason"] == "end_of_data"
    assert t["exit_time"] == candles["time"][5]
    assert t["exit_price"] == pytest.approx(106)
    assert t["r_multiple"] == pytest.approx(1.2)
