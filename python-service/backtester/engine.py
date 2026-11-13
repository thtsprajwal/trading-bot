"""Bar-by-bar backtest engine (long only).  >>> YOU implement this file. <<<"""

from __future__ import annotations

from typing import Callable

import pandas as pd

StrategyFn = Callable[[pd.DataFrame], "str | None"]


def run(
    candles: pd.DataFrame,
    strategy_fn: StrategyFn,
    stop_pct: float = 5.0,
    target_pct: float = 10.0,
) -> list[dict]:
    """Walk through candles one at a time and simulate trades.

    Fill rules:
      * For each candle i, call strategy_fn(candles[:i+1]) -> the strategy only
        sees candles up to and including i (no lookahead).
      * A "buy" signal on candle i enters at candle i+1's OPEN.
        stop   = entry * (1 - stop_pct / 100)
        target = entry * (1 + target_pct / 100)
      * While in a trade, on each candle:
          - if the candle OPENS at or beyond the stop (open <= stop),
            exit at that open (gap through the stop)            -> "stop"
          - stop hit if low <= stop                             -> "stop"
          - target hit if high >= target                        -> "target"
          - both stop and target touched on the same candle -> assume the stop
            (worst case, since we can't know which came first)
      * One position at a time: ignore signals while in a trade.
      * A trade still open after the last candle closes at the last close with
        exit_reason "end_of_data".

    Returns:
        A list of trade dicts, oldest first, each with:
        entry_time, entry_price, stop, target, exit_time, exit_price,
        exit_reason ("stop" | "target" | "end_of_data"),
        pnl_points  = exit_price - entry_price,
        pnl_pct     = pnl_points / entry_price * 100,
        r_multiple  = pnl_points / (entry_price - stop).
    """
    # TODO: loop over candle indexes (hint: range(len(candles)), candles.iloc[i])
    # TODO: track state: in_trade? current trade dict? pending entry from last signal?
    # TODO: decide the order of checks on each candle: pending entry -> exits -> new signal?
    #       Can a trade exit on its own entry candle? Decide and write it here.
    # TODO: apply the fill rules above, append finished trades to a list
    # TODO: close any open trade at the end with "end_of_data"
    raise NotImplementedError("TODO: implement backtester.engine.run")
