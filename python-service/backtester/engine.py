"""Bar-by-bar backtest engine (long only)."""

from __future__ import annotations

from typing import Callable

import pandas as pd

StrategyFn = Callable[[pd.DataFrame], "str | None"]


def _close_trade(trade, exit_time, exit_price, reason):
    """Finish a trade: add when/where/why we sold, and work out the result."""
    pnl_points = exit_price - trade["entry_price"]
    risk_points = trade["entry_price"] - trade["stop"]
    return {
        **trade,
        "exit_time": exit_time,
        "exit_price": exit_price,
        "exit_reason": reason,
        "pnl_points": pnl_points,
        "pnl_pct": pnl_points / trade["entry_price"] * 100,
        "r_multiple": pnl_points / risk_points,
    }


def run(
    candles: pd.DataFrame,
    strategy_fn: StrategyFn,
    stop_pct: float = 5.0,
    target_pct: float = 10.0,
) -> list[dict]:
    """Replay candles one day at a time and return the list of finished trades.

    Each day: 1) enter if yesterday said "buy", 2) check stop/target exits,
    3) if flat, ask the strategy (it only sees candles up to today).
    After the loop: close any open trade at the last close ("end_of_data").
    """
    trades = []
    trade = None
    buy_next_open = False

    for i in range(len(candles)):
        candle = candles.iloc[i]

        # 1. ENTER at today's open if yesterday said "buy"
        if buy_next_open:
            entry = candle["open"]
            trade = {
                "entry_time": candle["time"],
                "entry_price": entry,
                "stop": entry * (1 - stop_pct / 100),
                "target": entry * (1 + target_pct / 100),
            }
            buy_next_open = False

        # 2. EXIT checks (worst case first: gap, then stop, then target)
        if trade is not None:
            if candle["open"] <= trade["stop"]:
                trades.append(_close_trade(trade, candle["time"], candle["open"], "stop"))
                trade = None
            elif candle["low"] <= trade["stop"]:
                trades.append(_close_trade(trade, candle["time"], trade["stop"], "stop"))
                trade = None
            elif candle["high"] >= trade["target"]:
                trades.append(_close_trade(trade, candle["time"], trade["target"], "target"))
                trade = None

        # 3. SIGNAL: only when flat, and only if there's a tomorrow to buy on
        is_last_candle = i == len(candles) - 1
        if trade is None and not is_last_candle:
            if strategy_fn(candles.iloc[: i + 1]) == "buy":
                buy_next_open = True

    # 4. CLEAN UP: still holding at the end of the data? Close at the last close.
    if trade is not None:
        last = candles.iloc[-1]
        trades.append(_close_trade(trade, last["time"], last["close"], "end_of_data"))

    return trades