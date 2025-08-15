import pandas as pd
import matplotlib.pyplot as plt

def plot_results(df: pd.DataFrame, equity_curve: list, symbol: str):
    """
    Plots the backtest results: price with SMAs and the equity curve.
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True,
                                   gridspec_kw={'height_ratios': [3, 1]})

    # Plot 1: Price and SMAs
    ax1.plot(df.index, df['Close'], label='Close Price')
    ax1.plot(df.index, df['sma_fast'], label='Fast SMA', alpha=0.7)
    ax1.plot(df.index, df['sma_slow'], label='Slow SMA', alpha=0.7)
    ax1.set_title(f'Backtest Results for {symbol}')
    ax1.set_ylabel('Price')
    ax1.legend()
    ax1.grid(True)

    # Plot 2: Equity Curve
    ax2.plot(df.index[-len(equity_curve):], equity_curve, label='Equity Curve', color='g')
    ax2.set_ylabel('Equity')
    ax2.set_xlabel('Date')
    ax2.legend()
    ax2.grid(True)

    plt.tight_layout()
    plt.savefig('backtest_results.png')
    print("\nPlot saved to backtest_results.png")
    plt.close()
