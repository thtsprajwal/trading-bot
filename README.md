# trading-bot

Trading-strategy backtester for NQ (E-mini Nasdaq-100 futures), part of a larger project.

```
trading-bot/
├── python-service/     backtester (Python)
│   ├── config.py       instrument + account settings, paths
│   ├── data/           loader.py + raw/ (your CSVs) + processed/ (generated cache)
│   ├── strategies/     trading signals          (hand-written)
│   ├── backtester/     simulation engine         (hand-written)
│   ├── risk/           position sizing           (hand-written)
│   ├── stats/          bootstrap stats (later)
│   ├── scripts/        one-off helper scripts
│   └── tests/          pytest tests
└── web/                Next.js front end (week 3)
```

## Setup

```bash
cd python-service
python3 -m venv .venv            # or: python3 -m venv --without-pip .venv (if ensurepip is missing)
.venv/bin/python -m pip install -r requirements.txt
```

Put `D_NQ.csv`, `4H_NQ.csv`, `1H_NQ.csv` in `python-service/data/raw/`.

## Run

```bash
cd python-service
.venv/bin/python -m pytest                    # tests
.venv/bin/python scripts/inspect_data.py      # data summary
```

After replacing a raw CSV, call `load_candles(tf, rebuild=True)` once (or delete `data/processed/`).

## Raw data format

- Line 1 is a title (`Time Series;NQH26;;;;;`), skipped.
- `;` separator, header `Date;Symbol;Open;High;Low;Close;Volume`.
- European numbers: `25.998,50` = 25998.50.
- Month-first dates: `1/30/2026` (daily) or `1/30/2026 12:00 PM` (intraday). Timezone unknown, kept naive.
- Newest row first. `Symbol` is the quarterly contract (NQH14 … NQH26).
