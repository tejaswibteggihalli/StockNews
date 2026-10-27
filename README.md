# StockScope — Stock Scraper GUI

Desktop stock-price dashboard using PySide6, yfinance, pandas, and Matplotlib.

## Fedora
```bash
sudo dnf install -y python3 python3-pip git
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Examples: `AAPL`, `MSFT`, `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `^NSEI`.

Features: multi-symbol fetch, selectable history period, watchlist, price table, closing-price chart, CSV export. Data availability and delays depend on the provider. `yfinance` is an unofficial Yahoo Finance wrapper; review provider terms before commercial use. Educational use only, not investment advice.

Tests: `python -m unittest discover -s tests -v`
See `TEAM_PLAN.md` for the four-person division.
