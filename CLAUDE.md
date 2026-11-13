# Trading bot: project rules

Monorepo: `python-service/` (backtester, Python) and `web/` (Next.js, coming in week 3).

## Who writes what
- `python-service/strategies/`, `python-service/backtester/`, `python-service/risk/` are **written by the user**.
  Do NOT implement them unless the user explicitly asks. Give hints, point at the failing test, and review their code instead.
- Claude may write boilerplate, config, data loading, scripts and tests.

## Data
- Get market data ONLY through `python-service/data/loader.py` (`load_candles`, `roll_dates`). Never read `data/raw/` or `data/processed/` directly anywhere else.
- Raw CSVs are gitignored; timestamps are naive (timezone unknown). Do not convert them.

## No lookahead
- Strategies only receive candles up to and including the current CLOSED candle.
- Orders fill on the NEXT candle (signal on candle i -> entry at candle i+1 open).

## How to explain things
- Explain every change in plain language. The user is new to Python but knows JS/Node well: compare to JS equivalents (e.g. list comprehension ≈ `.map()`, `dict` ≈ object, `pip`/`requirements.txt` ≈ `npm`/`package.json`).

## Commands (run from `python-service/`)
- Tests: `.venv/bin/python -m pytest`
- Data summary: `.venv/bin/python scripts/inspect_data.py`
- Note: this machine has no `python3-venv`/ensurepip; the venv was created with
  `python3 -m venv --without-pip .venv` and packages installed with
  `python3 -m pip --python .venv/bin/python install -r requirements.txt`.
