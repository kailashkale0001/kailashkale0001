import unittest
import pandas as pd
from backtest import max_drawdown

class TestBacktest(unittest.TestCase):

    def test_max_drawdown_empty(self):
        equity = pd.Series([], dtype=float)
        self.assertEqual(max_drawdown(equity), 0.0)

    def test_max_drawdown_no_drawdown(self):
        equity = pd.Series([100, 110, 120, 130])
        self.assertEqual(max_drawdown(equity), 0.0)

    def test_max_drawdown_simple(self):
        equity = pd.Series([100, 110, 105, 120, 90, 130])
        # Peak is 120, trough is 90. Drawdown is (90-120)/120 = -0.25
        self.assertAlmostEqual(max_drawdown(equity), -0.25)

    def test_max_drawdown_from_start(self):
        equity = pd.Series([100, 80, 90, 70])
        # Peak is 100, trough is 70. Drawdown is (70-100)/100 = -0.30
        self.assertAlmostEqual(max_drawdown(equity), -0.30)

if __name__ == "__main__":
    unittest.main()
