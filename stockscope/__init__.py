"""
StockScope package.

Person 3 public API (storage + export) is re-exported here so the GUI can do:

    from stockscope import add_symbol, list_symbols, export_csv, export_all
"""

from stockscope.storage import (
    WatchlistStore,
    add_symbol,
    remove_symbol,
    list_symbols,
    load_watchlist,
    save_watchlist,
)
from stockscope.exporter import (
    export_csv,
    export_json,
    export_all,
    validate_records,
)

__all__ = [
    "WatchlistStore",
    "add_symbol",
    "remove_symbol",
    "list_symbols",
    "load_watchlist",
    "save_watchlist",
    "export_csv",
    "export_json",
    "export_all",
    "validate_records",
]
