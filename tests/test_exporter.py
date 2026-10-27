"""
Person 3 tests – exporter.py
Must fail if CSV/JSON export or validation is removed.
"""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from stockscope.exporter import (
    export_csv,
    export_json,
    export_all,
    validate_records,
)


SAMPLE_RECORDS = [
    {"Date": "2026-10-01", "Open": 100.0, "High": 105.0, "Low": 99.0, "Close": 103.0, "Volume": 1000000},
    {"Date": "2026-10-02", "Open": 103.0, "High": 108.0, "Low": 102.0, "Close": 107.0, "Volume": 1200000},
]


class TestExporter(unittest.TestCase):
    def test_validate_records(self):
        ok, msg = validate_records(SAMPLE_RECORDS)
        self.assertTrue(ok)
        ok, msg = validate_records([])
        self.assertFalse(ok)
        ok, msg = validate_records(None)  # type: ignore
        self.assertFalse(ok)

    def test_export_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = export_csv("AAPL", SAMPLE_RECORDS, Path(tmp) / "aapl.csv")
            self.assertTrue(Path(path).exists())
            with open(path, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["Close"], "103.0")
            self.assertIn("Date", rows[0])

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = export_json(
                "RELIANCE.NS",
                SAMPLE_RECORDS,
                Path(tmp) / "rel.json",
                meta={"period": "1M", "currency": "INR"},
            )
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self.assertEqual(data["symbol"], "RELIANCE.NS")
            self.assertEqual(data["count"], 2)
            self.assertEqual(data["meta"]["currency"], "INR")
            self.assertEqual(len(data["records"]), 2)

    def test_export_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = export_all("MSFT", SAMPLE_RECORDS, tmp, basename="msft_test")
            self.assertEqual(set(paths.keys()), {"csv", "json"})
            for p in paths.values():
                self.assertTrue(Path(p).exists())
                self.assertGreater(Path(p).stat().st_size, 20)

    def test_export_csv_empty_still_writes_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = export_csv("EMPTY", [], Path(tmp) / "empty.csv")
            text = Path(path).read_text(encoding="utf-8")
            self.assertIn("Date", text)
            self.assertIn("Close", text)


if __name__ == "__main__":
    unittest.main()
