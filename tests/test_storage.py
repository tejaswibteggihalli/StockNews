"""
Person 3 tests – storage.py (watchlist)
Must fail if core watchlist features are removed.
"""

import tempfile
import unittest
from pathlib import Path

from stockscope.storage import WatchlistStore


class TestWatchlistStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "watchlist.json"
        self.store = WatchlistStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_list(self):
        self.assertTrue(self.store.add("aapl"))
        self.assertTrue(self.store.add("MSFT"))
        self.assertEqual(self.store.list(), ["AAPL", "MSFT"])
        self.assertEqual(self.store.count(), 2)

    def test_rejects_duplicates(self):
        self.assertTrue(self.store.add("RELIANCE.NS"))
        self.assertFalse(self.store.add("reliance.ns"))  # same after normalize
        self.assertEqual(self.store.count(), 1)

    def test_rejects_empty(self):
        self.assertFalse(self.store.add(""))
        self.assertFalse(self.store.add("   "))
        self.assertEqual(self.store.count(), 0)

    def test_remove(self):
        self.store.add("NVDA")
        self.assertTrue(self.store.remove("nvda"))
        self.assertFalse(self.store.contains("NVDA"))
        self.assertFalse(self.store.remove("NVDA"))  # already gone

    def test_persistence(self):
        self.store.add("TCS.NS")
        self.store.add("INFY.NS")
        # Reload from same file
        store2 = WatchlistStore(self.path)
        self.assertEqual(store2.list(), ["TCS.NS", "INFY.NS"])

    def test_add_many_and_clear(self):
        added = self.store.add_many(["AAPL", "AAPL", "MSFT", ""])
        self.assertEqual(added, ["AAPL", "MSFT"])
        self.store.clear()
        self.assertEqual(self.store.count(), 0)


if __name__ == "__main__":
    unittest.main()
