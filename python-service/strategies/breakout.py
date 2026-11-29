"""20-candle breakout strategy.  >>> YOU implement this file. <<<"""

from __future__ import annotations

import pandas as pd

LOOKBACK = 20


def signal(candles: pd.DataFrame) -> str | None:
    




    """Decide whether to go long on the next candle.

    Args:
        candles: history up to and including the latest CLOSED candle
            (oldest -> newest, columns as returned by data.loader.load_candles).
            The engine never passes future candles, so there is no lookahead here.

    Returns:
        "buy" if the last close > the highest high of the previous LOOKBACK
        candles (NOT counting the last candle itself), otherwise None.
        Also None when there are fewer than LOOKBACK + 1 candles.
    """
    # TODO: if there aren't enough candles yet, return None
    # TODO: take the LOOKBACK candles BEFORE the last one (hint: slicing with negative indexes, .iloc)
    # TODO: compare the last close with the max of their highs
    raise NotImplementedError("TODO: implement breakout.signal")
