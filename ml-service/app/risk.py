"""Transparent volatility-based risk score."""
import math

import pandas as pd

from app import config

LOOKBACK_DAYS = 250


def load_processed(symbol: str) -> pd.DataFrame:
    path = config.PROCESSED_DIR / f"{symbol}.csv"
    if not path.exists():
        raise FileNotFoundError(f"No processed data for {symbol}. Run: python -m app.ingest")
    return pd.read_csv(path, index_col=0, parse_dates=True)


def level_from_percentile(percentile: float) -> str:
    if percentile < 33:
        return "LOW"
    if percentile < 66:
        return "MEDIUM"
    return "HIGH"


def compute_risk(df: pd.DataFrame) -> dict:
    """Rank current 10-day volatility against the last 250 trading days."""
    vol = df["vol_10"].dropna().tail(LOOKBACK_DAYS)
    if len(vol) < 30:
        raise ValueError("Not enough history to compute risk")
    current = float(vol.iloc[-1])
    percentile = float((vol <= current).mean() * 100)
    last = df.dropna(subset=["close"]).iloc[-1]
    return {
        "as_of": df.dropna(subset=["close"]).index[-1].strftime("%Y-%m-%d"),
        "close": round(float(last["close"]), 2),
        "volatility_10d_daily": round(current, 5),
        "volatility_annualised": round(current * math.sqrt(252), 4),
        "volatility_percentile": round(percentile, 1),
        "risk_level": level_from_percentile(percentile),
    }