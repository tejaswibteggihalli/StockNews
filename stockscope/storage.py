from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

DEFAULT_WATCHLIST_PATH = Path.home() / ".local" / "share" / "stockscope" / "watchlist.json"


class WatchlistStore:
    def __init__(self, path: Optional[Path | str] = None) -> None:
        self.path = Path(path) if path else DEFAULT_WATCHLIST_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._symbols: list[str] = []
        self.load()

    def load(self) -> list[str]:
        if not self.path.exists():
            self._symbols = []
            return self._symbols

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                seen: set[str] = set()
                cleaned: list[str] = []
                for item in raw:
                    sym = _normalize(item)
                    if sym and sym not in seen:
                        seen.add(sym)
                        cleaned.append(sym)
                self._symbols = cleaned
            else:
                self._symbols = []
        except (json.JSONDecodeError, OSError):
            self._symbols = []

        return list(self._symbols)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._symbols, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add(self, symbol: str) -> bool:
        sym = _normalize(symbol)
        if not sym or sym in self._symbols:
            return False
        self._symbols.append(sym)
        self.save()
        return True

    def add_many(self, symbols: list[str]) -> list[str]:
        added: list[str] = []
        for s in symbols:
            if self.add(s):
                added.append(_normalize(s))
        return added

    def remove(self, symbol: str) -> bool:
        sym = _normalize(symbol)
        if sym not in self._symbols:
            return False
        self._symbols = [s for s in self._symbols if s != sym]
        self.save()
        return True

    def clear(self) -> None:
        self._symbols = []
        self.save()

    def list(self) -> list[str]:
        return list(self._symbols)

    def contains(self, symbol: str) -> bool:
        return _normalize(symbol) in self._symbols

    def count(self) -> int:
        return len(self._symbols)

    def __len__(self) -> int:
        return len(self._symbols)

    def __contains__(self, symbol: object) -> bool:
        if not isinstance(symbol, str):
            return False
        return self.contains(symbol)

    def __iter__(self):
        return iter(self._symbols)


def _normalize(symbol: str) -> str:
    if not isinstance(symbol, str):
        return ""
    return symbol.strip().upper()


_default_store: Optional[WatchlistStore] = None


def _store() -> WatchlistStore:
    global _default_store
    if _default_store is None:
        _default_store = WatchlistStore()
    return _default_store


def load_watchlist() -> list[str]:
    return _store().load()


def save_watchlist(symbols: list[str]) -> None:
    store = _store()
    store.clear()
    store.add_many(symbols)


def add_symbol(symbol: str) -> bool:
    return _store().add(symbol)


def remove_symbol(symbol: str) -> bool:
    return _store().remove(symbol)


def list_symbols() -> list[str]:
    return _store().list()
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
