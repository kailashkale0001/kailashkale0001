import unittest
from broker import PaperBroker

class TestPaperBrokerShort(unittest.TestCase):
    def setUp(self):
        self.broker = PaperBroker(starting_cash=10000)

    def test_open_short(self):
        self.broker.sell(price=100, qty=10, sl=101, tp=98)
        self.assertEqual(self.broker.cash, 11000) # 10000 + 100*10
        self.assertIsNotNone(self.broker.position)
        self.assertEqual(self.broker.position.side, "SHORT")
        self.assertEqual(self.broker.position.qty, 10)
        self.assertEqual(self.broker.position.entry, 100)

    def test_close_short(self):
        self.broker.sell(price=100, qty=10, sl=101, tp=98)
        self.broker.buy(price=99, qty=5) # cover 5 shares
        self.assertEqual(self.broker.cash, 11000 - (99*5))
        self.assertEqual(self.broker.position.qty, 5)
        self.broker.buy(price=98, qty=5) # cover remaining 5
        self.assertEqual(self.broker.cash, 11000 - (99*5) - (98*5))
        self.assertIsNone(self.broker.position)

    def test_equity_short(self):
        self.broker.sell(price=100, qty=10, sl=101, tp=98)
        # Equity = cash + (entry - current_price) * qty
        self.assertEqual(self.broker.equity(price=99), 11000 + (100 - 99) * 10) # Profit
        self.assertEqual(self.broker.equity(price=101), 11000 + (100 - 101) * 10) # Loss

    def test_update_risk_sl_short(self):
        self.broker.sell(price=100, qty=10, sl=101, tp=98)
        self.broker.update_risk(price=102) # SL should trigger
        self.assertIsNone(self.broker.position)
        self.assertEqual(self.broker.cash, 11000 - (102*10))

    def test_update_risk_tp_short(self):
        self.broker.sell(price=100, qty=10, sl=101, tp=98)
        self.broker.update_risk(price=97) # TP should trigger
        self.assertIsNone(self.broker.position)
        self.assertEqual(self.broker.cash, 11000 - (97*10))

if __name__ == "__main__":
    unittest.main()
