import json
from pathlib import Path

PATH = Path.home() / ".local" / "share" / "stockscope" / "watchlist.json"

def load_watchlist():
    if not PATH.exists():
        return ["AAPL", "MSFT", "RELIANCE.NS", "TCS.NS"]
    try:
        values = json.loads(PATH.read_text(encoding="utf-8"))
        return sorted(set(str(x).strip().upper() for x in values if str(x).strip()))
    except (OSError, ValueError, TypeError):
        return []

def save_watchlist(symbols):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    clean = sorted(set(str(x).strip().upper() for x in symbols if str(x).strip()))
    PATH.write_text(json.dumps(clean, indent=2), encoding="utf-8")
    return str(PATH)
