import pandas as pd
import numpy as np
from strategy import SMAStrategy, SMAConfig
from broker import PaperBroker

# ------------------------- Backtest -------------------------

def backtest(df: pd.DataFrame, strat: SMAStrategy, broker: PaperBroker, cfg: SMAConfig):
    df = strat.indicators(df)
    df = df.dropna().copy()

    entry_price = None
    for idx, row in df.iterrows():
        price = float(row["Close"])
        signal = int(row["signal"])
        # Exit conditions
        broker.update_risk(price)
        # Entry/exit based on crossover
        if signal == 1:
            if broker.position is None:
                # Go long
                risk_per_share = price * cfg.sl_pct
                if risk_per_share <= 0: continue
                risk_budget = broker.equity(price) * cfg.max_risk_pct
                qty = int(max(risk_budget // risk_per_share, 0))
                if qty <= 0: continue
                sl = price * (1 - cfg.sl_pct)
                tp = price * (1 + cfg.tp_pct)
                broker.buy(price, qty, sl, tp)
            elif broker.position.side == "SHORT":
                # Cover short
                broker.buy(price, broker.position.qty)
        elif signal == -1:
            if broker.position is None:
                # Go short
                risk_per_share = price * cfg.sl_pct
                if risk_per_share <= 0: continue
                risk_budget = broker.equity(price) * cfg.max_risk_pct
                qty = int(max(risk_budget // risk_per_share, 0))
                if qty <= 0: continue
                sl = price * (1 + cfg.sl_pct) # SL for short is above entry
                tp = price * (1 - cfg.tp_pct) # TP for short is below entry
                broker.sell(price, qty, sl, tp)
            elif broker.position.side == "LONG":
                # Close long
                broker.sell(price, broker.position.qty)

        broker.equity_curve.append(broker.equity(price))

    # Calculate trades for both long and short
    long_trades = np.sum(np.diff((df["signal"]==1).astype(int))==1)
    short_trades = np.sum(np.diff((df["signal"]==-1).astype(int))==1)

    results = {
        "final_equity": broker.equity(df["Close"].iloc[-1]) if len(df) else broker.cash,
        "trades": long_trades + short_trades,
        "max_drawdown": max_drawdown(pd.Series(broker.equity_curve)) if broker.equity_curve else 0.0,
        "equity_curve_len": len(broker.equity_curve)
    }
    return results, df


def max_drawdown(equity: pd.Series) -> float:
    if equity.empty:
        return 0.0
    roll_max = equity.cummax()
    drawdown = (equity - roll_max) / roll_max
    return float(drawdown.min())
