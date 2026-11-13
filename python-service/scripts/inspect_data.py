"""Quick summary of every timeframe. Run from python-service/:

    .venv/bin/python scripts/inspect_data.py
"""

import sys
from pathlib import Path

# Running a file directly puts only scripts/ on the import path; add python-service/
# so `import data.loader` works (like setting NODE_PATH).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.loader import load_candles, roll_dates  # noqa: E402


def main() -> None:
    for tf in ("1D", "4H", "1H"):
        df = load_candles(tf)
        print(f"== {tf}")
        print(f"  rows:       {len(df):,}")
        print(f"  first:      {df['time'].iloc[0]}")
        print(f"  last:       {df['time'].iloc[-1]}")
        print(f"  contracts:  {df['symbol'].nunique()}")
        print(f"  rollovers:  {len(roll_dates(df))}")


if __name__ == "__main__":  # like `if (require.main === module)` in Node
    main()
