import html, json
from pathlib import Path
from datetime import datetime, timezone

def export_json(record, output_path):
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path.resolve())

def export_html(record, output_path):
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for item in record.get("results", []):
        cells = [item.get("module", ""), item.get("status", ""), item.get("summary", ""),
                 json.dumps(item.get("data", {}), indent=2, ensure_ascii=False)]
        rows.append("<tr>" + "".join("<td><pre>" + html.escape(str(c)) + "</pre></td>" for c in cells) + "</tr>")
    title = html.escape(str(record.get("target", "")))
    body = ("<!doctype html><html><head><meta charset='utf-8'><title>OSINTX report</title>"
            "<style>body{font:15px sans-serif;background:#10141d;color:#eee;margin:2rem}"
            "h1{color:#65e6c2}table{border-collapse:collapse;width:100%}td,th{border:1px solid #455;padding:8px}"
            "pre{white-space:pre-wrap;overflow-wrap:anywhere}</style></head><body>"
            f"<h1>OSINTX report</h1><p>Target: {title}</p><p>Generated: {html.escape(datetime.now(timezone.utc).isoformat())}</p>"
            "<p>Passive checks only; verify findings independently.</p><table><tr><th>Module</th><th>Status</th><th>Summary</th><th>Data</th></tr>"
            + "".join(rows) + "</table></body></html>")
    path.write_text(body, encoding="utf-8")
    return str(path.resolve())
