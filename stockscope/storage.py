
import json
from pathlib import Path

WATCHLIST_PATH = (
    Path.home()
    / ".local"
    / "share"
    / "stockscope"
    / "watchlist.json"
)


def load_watchlist():
    """Load saved tickers or return the default watchlist."""

    if not WATCHLIST_PATH.exists():
        return [
            "AAPL",
            "MSFT",
            "RELIANCE.NS",
            "TCS.NS",
        ]

    try:
        data = json.loads(
            WATCHLIST_PATH.read_text(encoding="utf-8")
        )

        if not isinstance(data, list):
            return []

        return sorted(
            {
                str(symbol).strip().upper()
                for symbol in data
                if str(symbol).strip()
            }
        )

    except (OSError, ValueError, TypeError):
        return []


def save_watchlist(symbols):
    """Save unique ticker symbols to a local JSON file."""

    cleaned_symbols = sorted(
        {
            str(symbol).strip().upper()
            for symbol in symbols
            if str(symbol).strip()
        }
    )

    WATCHLIST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    WATCHLIST_PATH.write_text(
        json.dumps(cleaned_symbols, indent=2),
        encoding="utf-8",
    )

    return str(WATCHLIST_PATH)


def add_ticker(symbol):
    """Add a ticker without creating duplicates."""

    symbol = str(symbol).strip().upper()

    if not symbol:
        raise ValueError("Ticker symbol cannot be empty.")

    symbols = load_watchlist()

    if symbol not in symbols:
        symbols.append(symbol)

    save_watchlist(symbols)

    return symbols


def remove_ticker(symbol):
    """Remove a ticker from the saved watchlist."""

    symbol = str(symbol).strip().upper()

    symbols = load_watchlist()

    updated_symbols = [
        item for item in symbols
        if item != symbol
    ]

    save_watchlist(updated_symbols)

    return updated_symbols
