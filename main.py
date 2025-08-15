from strategy import SMAConfig, SMAStrategy
from data import load_data
from broker import PaperBroker
from backtest import backtest
from live import paper_live
from plotting import plot_results

# ------------------------- Main -------------------------
if __name__ == "__main__":
    cfg = SMAConfig(fast=10, slow=30, sl_pct=0.01, tp_pct=0.02, max_risk_pct=0.01)
    symbol = "RELIANCE.NS"  # NSE Reliance (adjust to your choice)
    try:
        df = load_data(symbol, tf="1d", lookback="2y")
    except Exception as e:
        print("Error loading data:", e)
        print("As a fallback, create a CSV with columns Date,Open,High,Low,Close,Volume and load with pd.read_csv.")
        raise

    broker_bt = PaperBroker(starting_cash=100000)
    strat = SMAStrategy(cfg)
    results, df_bt = backtest(df, strat, broker_bt, cfg)

    print("Backtest on", symbol)
    for k, v in results.items():
        print(f"{k}: {v}")

    # Plot results
    plot_results(df_bt, broker_bt.equity_curve, symbol)

    # Run a quick paper-live pass over the same data (for demo)
    broker_live = PaperBroker(starting_cash=100000)
    paper_live(df.tail(200), strat, broker_live, cfg)
    print("\nPaper-live final equity:", broker_live.equity(df["Close"].iloc[-1]))
    if broker_live.position:
        print("Open paper position:", broker_live.position)
    else:
        print("No open paper position.")
