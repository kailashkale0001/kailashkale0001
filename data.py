import pandas as pd
try:
    import yfinance as yf
except Exception:
    yf = None

# ------------------------- Data Helpers -------------------------

def load_data(symbol: str = "RELIANCE.NS", tf: str = "1d", lookback: str = "2y") -> pd.DataFrame:
    if yf is None:
        raise RuntimeError("yfinance not installed. Try: pip install yfinance")
    data = yf.download(symbol, interval=tf, period=lookback, auto_adjust=True)
    data = data.rename(columns=str.title)
    return data.dropna()
