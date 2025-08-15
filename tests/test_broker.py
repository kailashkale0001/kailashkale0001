import unittest
from broker import PaperBroker

class TestPaperBroker(unittest.TestCase):
    def setUp(self):
        self.broker = PaperBroker(starting_cash=10000)

    def test_initial_state(self):
        self.assertEqual(self.broker.cash, 10000)
        self.assertIsNone(self.broker.position)

    def test_buy(self):
        self.broker.buy(price=100, qty=10, sl=99, tp=102)
        self.assertEqual(self.broker.cash, 9000)
        self.assertIsNotNone(self.broker.position)
        self.assertEqual(self.broker.position.side, "LONG")
        self.assertEqual(self.broker.position.qty, 10)
        self.assertEqual(self.broker.position.entry, 100)

    def test_buy_insufficient_funds(self):
        self.broker.buy(price=100, qty=101, sl=99, tp=102) # attempts to buy more than cash
        self.assertEqual(self.broker.cash, 0) # 100 * 100 = 10000
        self.assertEqual(self.broker.position.qty, 100)

    def test_sell(self):
        self.broker.buy(price=100, qty=10, sl=99, tp=102)
        self.broker.sell(price=101, qty=5)
        self.assertEqual(self.broker.cash, 9000 + 505)
        self.assertEqual(self.broker.position.qty, 5)
        self.broker.sell(price=102, qty=5)
        self.assertEqual(self.broker.cash, 9000 + 505 + 510)
        self.assertIsNone(self.broker.position)

    def test_equity(self):
        self.broker.buy(price=100, qty=10, sl=99, tp=102)
        self.assertEqual(self.broker.equity(price=101), 9010) # 9000 cash + 10 * (101-100) profit
        self.assertEqual(self.broker.equity(price=99), 8990)  # 9000 cash + 10 * (99-100) loss

    def test_update_risk_sl(self):
        self.broker.buy(price=100, qty=10, sl=99, tp=102)
        self.broker.update_risk(price=98) # SL should trigger
        self.assertIsNone(self.broker.position)
        self.assertEqual(self.broker.cash, 9000 + 980) # Closed at 98

    def test_update_risk_tp(self):
        self.broker.buy(price=100, qty=10, sl=99, tp=102)
        self.broker.update_risk(price=103) # TP should trigger
        self.assertIsNone(self.broker.position)
        self.assertEqual(self.broker.cash, 9000 + 1030) # Closed at 103

if __name__ == "__main__":
    unittest.main()
