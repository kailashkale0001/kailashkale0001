import pandas as pd
from strategy import SMAStrategy, SMAConfig
from broker import PaperBroker

# ------------------------- Live (Paper) Loop -------------------------

def paper_live(df: pd.DataFrame, strat: SMAStrategy, broker: PaperBroker, cfg: SMAConfig):
    df_ind = strat.indicators(df)
    df_ind = df_ind.dropna().copy()
    last_signal = 0
    for idx, row in df_ind.iterrows():
        price = float(row["Close"])
        signal = int(row["signal"])
        broker.update_risk(price)

        # Using a simple crossover logic for live simulation
        if signal == 1 and last_signal != 1:
            if broker.position and broker.position.side == "SHORT":
                broker.buy(price, broker.position.qty) # Cover short
            elif broker.position is None:
                risk_per_share = price * cfg.sl_pct
                risk_budget = broker.equity(price) * cfg.max_risk_pct
                qty = int(max(risk_budget // risk_per_share, 0))
                if qty > 0:
                    sl = price * (1 - cfg.sl_pct)
                    tp = price * (1 + cfg.tp_pct)
                    broker.buy(price, qty, sl, tp) # Go long

        elif signal == -1 and last_signal != -1:
            if broker.position and broker.position.side == "LONG":
                broker.sell(price, broker.position.qty) # Close long
            elif broker.position is None:
                risk_per_share = price * cfg.sl_pct
                risk_budget = broker.equity(price) * cfg.max_risk_pct
                qty = int(max(risk_budget // risk_per_share, 0))
                if qty > 0:
                    sl = price * (1 + cfg.sl_pct)
                    tp = price * (1 - cfg.tp_pct)
                    broker.sell(price, qty, sl, tp) # Go short

        last_signal = signal
        # time.sleep(1)
