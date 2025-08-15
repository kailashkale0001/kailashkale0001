from dataclasses import dataclass
import pandas as pd

# ------------------------- Strategy -------------------------
@dataclass
class SMAConfig:
    fast: int = 10
    slow: int = 30
    sl_pct: float = 0.01   # 1% stop loss
    tp_pct: float = 0.02   # 2% take profit
    max_risk_pct: float = 0.01  # risk per trade vs. equity

class SMAStrategy:
    def __init__(self, cfg: SMAConfig):
        self.cfg = cfg

    def indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["sma_fast"] = df["Close"].rolling(self.cfg.fast).mean()
        df["sma_slow"] = df["Close"].rolling(self.cfg.slow).mean()
        df["signal"] = 0
        df.loc[df["sma_fast"] > df["sma_slow"], "signal"] = 1
        df.loc[df["sma_fast"] < df["sma_slow"], "signal"] = -1
        return df
