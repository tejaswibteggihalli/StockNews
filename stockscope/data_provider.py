from datetime import datetime
import yfinance as yf

PERIODS = {
    "1D": ("5d", "5m"), "5D": ("5d", "15m"), "1M": ("1mo", "1d"),
    "3M": ("3mo", "1d"), "6M": ("6mo", "1d"), "1Y": ("1y", "1d"),
    "5Y": ("5y", "1wk"),
}

def normalize_symbol(symbol):
    return symbol.strip().upper()

def fetch_history(symbol, period="1M"):
    symbol = normalize_symbol(symbol)
    if not symbol or any(ch.isspace() for ch in symbol):
        raise ValueError("Enter a valid ticker symbol.")
    if period not in PERIODS:
        raise ValueError("Unsupported history period.")
    yf_period, interval = PERIODS[period]
    ticker = yf.Ticker(symbol)
    history = ticker.history(period=yf_period, interval=interval, auto_adjust=False)
    if history is None or history.empty:
        raise ValueError(f"No history returned for {symbol}; check the ticker or try later.")
    history = history.reset_index()
    date_col = "Datetime" if "Datetime" in history.columns else "Date"
    records = []
    for _, row in history.iterrows():
        stamp = row.get(date_col)
        records.append({
            "date": stamp.isoformat() if hasattr(stamp, "isoformat") else str(stamp),
            "open": number(row.get("Open")), "high": number(row.get("High")),
            "low": number(row.get("Low")), "close": number(row.get("Close")),
            "volume": number(row.get("Volume")),
        })
    valid = [r for r in records if r["close"] is not None]
    if not valid:
        raise ValueError(f"No closing prices available for {symbol}.")
    previous = valid[-2]["close"] if len(valid) > 1 else None
    latest = valid[-1]["close"]
    change = latest - previous if previous not in (None, 0) else None
    try:
        currency = ticker.fast_info.get("currency") or ""
    except Exception:
        currency = ""
    return {
        "symbol": symbol, "period": period, "currency": str(currency),
        "latest_close": latest, "change": change,
        "change_pct": change / previous * 100 if change is not None else None,
        "latest_volume": valid[-1]["volume"], "records": records,
        "fetched_at": datetime.now().astimezone().isoformat(),
    }

def number(value):
    try:
        n = float(value)
        return n if n == n else None
    except (TypeError, ValueError):
        return None
