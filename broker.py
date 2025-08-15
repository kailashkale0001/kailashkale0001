from dataclasses import dataclass
from typing import Optional
import numpy as np

# ------------------------- Paper Broker -------------------------
@dataclass
class Position:
    side: str
    qty: float
    entry: float
    sl: float
    tp: float

class PaperBroker:
    def __init__(self, starting_cash: float = 100000.0):
        self.cash = starting_cash
        self.position: Optional[Position] = None
        self.equity_curve = []

    def _position_value(self, price: float) -> float:
        if not self.position:
            return 0.0
        sign = 1 if self.position.side == "LONG" else -1
        return sign * self.position.qty * (price - self.position.entry)

    def equity(self, price: float) -> float:
        return self.cash + self._position_value(price)

    def buy(self, price: float, qty: float, sl: float = 0, tp: float = 0):
        # To open a long position or close a short one
        if self.position and self.position.side == "SHORT":
            self.close_short(price, qty)
        elif self.position is None:
            self.open_long(price, qty, sl, tp)

    def sell(self, price: float, qty: float, sl: float = 0, tp: float = 0):
        # To open a short position or close a long one
        if self.position and self.position.side == "LONG":
            self.close_long(price, qty)
        elif self.position is None:
            self.open_short(price, qty, sl, tp)

    def open_long(self, price: float, qty: float, sl: float, tp: float):
        cost = qty * price
        if cost > self.cash:
            qty = np.floor(self.cash / price)
            cost = qty * price
        if qty <= 0:
            return
        self.cash -= cost
        self.position = Position("LONG", qty, price, sl, tp)

    def close_long(self, price: float, qty: float):
        if not (self.position and self.position.side == "LONG"):
            return
        qty = min(qty, self.position.qty)
        proceeds = qty * price
        self.cash += proceeds
        self.position.qty -= qty
        if self.position.qty <= 0:
            self.position = None

    def open_short(self, price: float, qty: float, sl: float, tp: float):
        # For simplicity, assume we can borrow shares to short
        cost = qty * price
        if cost > self.cash: # Simplified margin check
            qty = np.floor(self.cash / price)
            cost = qty * price
        if qty <= 0:
            return
        self.cash += cost # Add proceeds to cash
        self.position = Position("SHORT", qty, price, sl, tp)

    def close_short(self, price: float, qty: float):
        if not (self.position and self.position.side == "SHORT"):
            return
        qty = min(qty, self.position.qty)
        cost = qty * price
        self.cash -= cost
        self.position.qty -= qty
        if self.position.qty <= 0:
            self.position = None

    def update_risk(self, price: float):
        if not self.position:
            return
        pos = self.position
        if pos.side == "LONG":
            if price <= pos.sl or price >= pos.tp:
                self.close_long(price, pos.qty)
        elif pos.side == "SHORT":
            # For short, SL is above entry, TP is below
            if price >= pos.sl or price <= pos.tp:
                self.close_short(price, pos.qty)
