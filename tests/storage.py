"""
StockScope - Watchlist Storage
Person 3 ownership: save/restore watchlist, add/remove, prevent duplicates
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional


DEFAULT_WATCHLIST_PATH = Path.home() / ".local" / "share" / "stockscope" / "watchlist.json"


class WatchlistStore:
    """
    Simple JSON-backed watchlist.

    - Symbols are stored uppercase and stripped
    - Duplicates are rejected
    - File is created on first write
    """

    def __init__(self, path: Optional[Path | str] = None) -> None:
        self.path = Path(path) if path else DEFAULT_WATCHLIST_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._symbols: list[str] = []
        self.load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def load(self) -> list[str]:
        """Load watchlist from disk. Returns the list of symbols."""
        if not self.path.exists():
            self._symbols = []
            return self._symbols

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                # Normalize and de-duplicate while preserving order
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
        """Write current watchlist to disk."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._symbols, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def add(self, symbol: str) -> bool:
        """
        Add a symbol. Returns True if added, False if it was a duplicate
        or invalid.
        """
        sym = _normalize(symbol)
        if not sym or sym in self._symbols:
            return False
        self._symbols.append(sym)
        self.save()
        return True

    def add_many(self, symbols: list[str]) -> list[str]:
        """
        Add multiple symbols. Returns the list of symbols that were
        actually added (skips duplicates / invalid).
        """
        added: list[str] = []
        for s in symbols:
            if self.add(s):
                added.append(_normalize(s))
        return added

    def remove(self, symbol: str) -> bool:
        """Remove a symbol. Returns True if it was present."""
        sym = _normalize(symbol)
        if sym not in self._symbols:
            return False
        self._symbols = [s for s in self._symbols if s != sym]
        self.save()
        return True

    def clear(self) -> None:
        self._symbols = []
        self.save()

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def list(self) -> list[str]:
        """Return a copy of the current watchlist."""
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
    """Uppercase, strip whitespace. Empty string means invalid."""
    if not isinstance(symbol, str):
        return ""
    return symbol.strip().upper()


# ------------------------------------------------------------------
# Module-level convenience (simple API for the GUI)
# ------------------------------------------------------------------

_default_store: Optional[WatchlistStore] = None


def _store() -> WatchlistStore:
    global _default_store
    if _default_store is None:
        _default_store = WatchlistStore()
    return _default_store


def load_watchlist() -> list[str]:
    return _store().load()


def save_watchlist(symbols: list[str]) -> None:
    """Replace the entire watchlist with the given list."""
    store = _store()
    store.clear()
    store.add_many(symbols)


def add_symbol(symbol: str) -> bool:
    return _store().add(symbol)


def remove_symbol(symbol: str) -> bool:
    return _store().remove(symbol)


def list_symbols() -> list[str]:
    return _store().list()
