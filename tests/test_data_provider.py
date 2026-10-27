import unittest
from stockscope.data_provider import normalize_symbol, PERIODS

class DataProviderTests(unittest.TestCase):
    def test_normalize_symbol(self):
        self.assertEqual(normalize_symbol(" reliance.ns "), "RELIANCE.NS")
    def test_periods(self):
        self.assertIn("1M", PERIODS)
        self.assertIn("1Y", PERIODS)

if __name__ == "__main__":
    unittest.main()
