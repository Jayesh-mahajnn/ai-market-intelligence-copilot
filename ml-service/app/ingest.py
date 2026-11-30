"""Download NSE prices, build features, save to CSV and (optionally) PostgreSQL.

Run from the ml-service folder:
    python -m app.ingest
"""
import logging

import pandas as pd
import yfinance as yf

from app import config
from app.features import build_features

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ingest")


def download_prices(symbol: str, period: str) -> pd.DataFrame:
    df = yf.download(symbol, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        raise ValueError(f"No data returned for {symbol}")
    # Newer yfinance returns MultiIndex columns even for one ticker.
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.index.name = "trade_date"
    return df.dropna(subset=["close"])


def save_to_db(symbol: str, df: pd.DataFrame) -> None:
    from sqlalchemy import create_engine, text

    engine = create_engine(config.DATABASE_URL)
    rows = df.reset_index()
    rows.insert(0, "symbol", symbol)
    rows["trade_date"] = rows["trade_date"].dt.date
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM prices WHERE symbol = :s"), {"s": symbol})
        rows.to_sql("prices", conn, if_exists="append", index=False,
                    method="multi", chunksize=500)


def main() -> None:
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ok, failed = [], []
    for symbol in config.SYMBOLS:
        try:
            prices = download_prices(symbol, config.HISTORY_PERIOD)
            prices.to_csv(config.RAW_DIR / f"{symbol}.csv")
            feats = build_features(prices)
            feats.to_csv(config.PROCESSED_DIR / f"{symbol}.csv")
            if config.DATABASE_URL:
                save_to_db(symbol, prices)
            log.info("%s: %d rows saved", symbol, len(prices))
            ok.append(symbol)
        except Exception as exc:  # keep going if one ticker fails
            log.error("%s failed: %s", symbol, exc)
            failed.append(symbol)
    log.info("Done. ok=%s failed=%s", ok, failed)


if __name__ == "__main__":
    main()
