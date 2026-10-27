import csv
from pathlib import Path

def export_csv(result, output_path):
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["symbol", "period", "date", "open", "high", "low", "close", "volume", "currency"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in result.get("records", []):
            writer.writerow({
                "symbol": result.get("symbol", ""), "period": result.get("period", ""),
                "date": row.get("date", ""), "open": row.get("open"),
                "high": row.get("high"), "low": row.get("low"),
                "close": row.get("close"), "volume": row.get("volume"),
                "currency": result.get("currency", ""),
            })
    return str(path.resolve())
