"""
StockScope - Data Export
Person 3 ownership: CSV (+ JSON) export of historical price records
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# Columns we expect in a typical yfinance-style history record
STANDARD_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "Adj Close",
    "Volume",
]

# Map common lowercase / alternate keys (Person 1 / data_provider style)
# to stable CSV headers so exports stay consistent after merge.
KEY_ALIASES = {
    "date": "Date",
    "open": "Open",
    "high": "High",
    "low": "Low",
    "close": "Close",
    "adj close": "Adj Close",
    "adj_close": "Adj Close",
    "adjclose": "Adj Close",
    "volume": "Volume",
}


def _canonical_key(key: str) -> str:
    """Normalize record keys to STANDARD_COLUMNS where possible."""
    if not isinstance(key, str):
        return str(key)
    stripped = key.strip()
    lower = stripped.lower()
    if lower in KEY_ALIASES:
        return KEY_ALIASES[lower]
    # already a standard column (any case)
    for col in STANDARD_COLUMNS:
        if lower == col.lower():
            return col
    return stripped


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_name(symbol: str) -> str:
    """Make a filesystem-safe basename from a ticker."""
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in symbol.strip())[:40]


def _normalize_records(records: list[dict]) -> list[dict]:
    """
    Ensure each record is a plain dict with canonical string keys.
    Accepts both Person 1 lowercase keys (date/open/...) and yfinance-style
    keys (Date/Open/...). Drops rows that are completely empty.
    """
    cleaned: list[dict] = []
    for row in records or []:
        if not isinstance(row, dict):
            continue
        item: dict = {}
        for k, v in row.items():
            item[_canonical_key(k)] = v
        if any(v is not None and v != "" for v in item.values()):
            cleaned.append(item)
    return cleaned


# ------------------------------------------------------------------
# CSV Export
# ------------------------------------------------------------------

def export_csv(
    symbol: str,
    records: list[dict],
    output_path: str | Path,
    extra_meta: Optional[dict[str, Any]] = None,
) -> str:
    """
    Write historical price records to CSV.

    Parameters
    ----------
    symbol : ticker symbol (used only for metadata / default naming)
    records : list of dicts (Date, Open, High, Low, Close, Volume, ...)
    output_path : destination file
    extra_meta : optional dict of extra fields (ignored in CSV body)

    Returns
    -------
    Absolute path of the written file.
    """
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)

    rows = _normalize_records(records)
    if not rows:
        # Still write a header-only file so the caller gets a valid CSV
        fieldnames = STANDARD_COLUMNS
    else:
        # Union of keys, preferring a stable order
        keys: list[str] = []
        seen: set[str] = set()
        for col in STANDARD_COLUMNS:
            if any(col in r for r in rows):
                keys.append(col)
                seen.add(col)
        for r in rows:
            for k in r:
                if k not in seen:
                    keys.append(k)
                    seen.add(k)
        fieldnames = keys

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            # Convert non-serializable values (e.g. Timestamps) to str
            safe = {k: ("" if v is None else v) for k, v in row.items()}
            writer.writerow(safe)

    return str(path.resolve())


# ------------------------------------------------------------------
# JSON Export
# ------------------------------------------------------------------

def export_json(
    symbol: str,
    records: list[dict],
    output_path: str | Path,
    meta: Optional[dict[str, Any]] = None,
) -> str:
    """
    Write historical price records + metadata to JSON.

    Returns absolute path of the written file.
    """
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "symbol": symbol.strip().upper(),
        "exported_at": _utcnow(),
        "tool": "StockScope",
        "count": len(records or []),
        "meta": meta or {},
        "records": _normalize_records(records),
    }

    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    return str(path.resolve())


# ------------------------------------------------------------------
# Convenience: export both formats
# ------------------------------------------------------------------

def export_all(
    symbol: str,
    records: list[dict],
    output_dir: str | Path,
    meta: Optional[dict[str, Any]] = None,
    basename: Optional[str] = None,
) -> dict[str, str]:
    """
    Write CSV + JSON into output_dir.
    Returns mapping of format → absolute path.
    """
    output_dir = Path(output_dir).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)

    base = basename or f"{_safe_name(symbol)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    return {
        "csv": export_csv(symbol, records, output_dir / f"{base}.csv", extra_meta=meta),
        "json": export_json(symbol, records, output_dir / f"{base}.json", meta=meta),
    }


# ------------------------------------------------------------------
# Validation helper (used before writing)
# ------------------------------------------------------------------

def validate_records(records: list[dict]) -> tuple[bool, str]:
    """
    Basic validation before export.
    Returns (ok, message).
    """
    if records is None:
        return False, "No records provided"
    if not isinstance(records, list):
        return False, "Records must be a list"
    if len(records) == 0:
        return False, "Records list is empty"
    if not all(isinstance(r, dict) for r in records):
        return False, "Each record must be a dict"
    return True, "ok"
