"""Feature engineering for next-day direction prediction.

Every feature at row t uses only data up to and including day t.
The target is the direction of day t+1, so there is no look-ahead leakage.
"""
import numpy as np
import pandas as pd

FEATURE_COLS = [
    "ret_1", "ret_5", "ret_10", "vol_10", "rsi_14",
    "macd", "macd_signal", "macd_hist",
    "sma_ratio_10_50", "volume_change",
]


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index using Wilder's smoothing."""
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    out = 100 - (100 / (1 + rs))
    # No losses in the window means a fully overbought reading.
    return out.where(avg_loss != 0, 100.0).where(avg_gain.notna())


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    line = ema_fast - ema_slow
    sig = line.ewm(span=signal, adjust=False).mean()
    return pd.DataFrame({"macd": line, "macd_signal": sig, "macd_hist": line - sig})


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Expects columns: close, volume (index = date). Returns features + target."""
    out = df.copy().sort_index()
    close = out["close"]

    out["ret_1"] = close.pct_change(1)
    out["ret_5"] = close.pct_change(5)
    out["ret_10"] = close.pct_change(10)
    out["vol_10"] = out["ret_1"].rolling(10).std()
    out["rsi_14"] = rsi(close, 14)
    out = out.join(macd(close))
    out["sma_ratio_10_50"] = close.rolling(10).mean() / close.rolling(50).mean()
    out["volume_change"] = out["volume"].pct_change().replace([np.inf, -np.inf], np.nan)

    # Target: 1 if tomorrow's close is higher than today's close.
    out["next_ret"] = close.shift(-1) / close - 1
    out["target"] = (out["next_ret"] > 0).astype("float")
    out.loc[out["next_ret"].isna(), "target"] = np.nan
    return out
