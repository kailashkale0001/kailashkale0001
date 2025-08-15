import unittest
import pandas as pd
import numpy as np
from strategy import SMAConfig, SMAStrategy

class TestSMAStrategy(unittest.TestCase):
    def setUp(self):
        self.cfg = SMAConfig(fast=3, slow=5, sl_pct=0.01, tp_pct=0.02, max_risk_pct=0.01)
        self.strategy = SMAStrategy(self.cfg)
        self.data = {
            "Close": [100, 101, 102, 103, 104, 105, 106, 105, 104, 103]
        }
        self.df = pd.DataFrame(self.data)

    def test_indicators(self):
        df_ind = self.strategy.indicators(self.df)

        # Test SMA calculations
        self.assertTrue("sma_fast" in df_ind.columns)
        self.assertTrue("sma_slow" in df_ind.columns)

        # Check a few values manually
        self.assertAlmostEqual(df_ind["sma_fast"].iloc[2], 101.0)
        self.assertAlmostEqual(df_ind["sma_slow"].iloc[4], 102.0)

        # Test signal generation
        self.assertTrue("signal" in df_ind.columns)
        # sma_fast > sma_slow -> signal 1
        # Example: index 4, fast=103, slow=102 -> signal 1
        self.assertEqual(df_ind["signal"].iloc[4], 1)
        # sma_fast < sma_slow -> signal -1
        # Example: index 9, fast=104, slow=104.2 -> sma_fast < sma_slow is false
        # Let's adjust data to make it more obvious
        self.data["Close"] = [100, 101, 102, 100, 99, 98, 97, 96, 95, 94]
        self.df = pd.DataFrame(self.data)
        df_ind = self.strategy.indicators(self.df)
        # Example: index 5, fast=99, slow=100 -> signal -1
        self.assertEqual(df_ind["signal"].iloc[5], -1)

if __name__ == "__main__":
    unittest.main()
