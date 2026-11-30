"""Walk-forward test: can we predict a high-volatility regime over the next 5 days?

Run from ml-service:  python -m app.train_volatility
"""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import TimeSeriesSplit
from xgboost import XGBClassifier

from app import config
from app.features import FEATURE_COLS

HORIZON = 5
VOL_FEATURES = FEATURE_COLS + ["vol_5", "vol_20", "abs_ret_1", "vol_ratio"]


def load(symbol: str) -> pd.DataFrame:
    df = pd.read_csv(config.PROCESSED_DIR / f"{symbol}.csv", index_col=0, parse_dates=True)
    r = df["ret_1"]
    df["vol_5"] = r.rolling(5).std()
    df["vol_20"] = r.rolling(20).std()
    df["abs_ret_1"] = r.abs()
    df["vol_ratio"] = df["vol_5"] / df["vol_20"]
    # "Normal" volatility = median of the past 250 days (uses only the past).
    threshold = df["vol_10"].rolling(250, min_periods=60).median()
    # Realised volatility over the NEXT 5 days (the future, so it is only the target).
    future_vol = r.rolling(HORIZON).std().shift(-HORIZON)
    df["target_vol"] = (future_vol > threshold).astype(float)
    df.loc[future_vol.isna() | threshold.isna(), "target_vol"] = np.nan
    df["now_high"] = (df["vol_10"] > threshold).astype(int)  # baseline: regime continues
    return df.replace([np.inf, -np.inf], np.nan).dropna(subset=VOL_FEATURES + ["target_vol"])


def evaluate(symbol: str) -> pd.DataFrame:
    df = load(symbol)
    X, y = df[VOL_FEATURES], df["target_vol"].astype(int)
    rows = []
    for fold, (tr, te) in enumerate(TimeSeriesSplit(n_splits=5, gap=HORIZON).split(X), start=1):
        model = XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                              subsample=0.8, colsample_bytree=0.8, eval_metric="logloss")
        model.fit(X.iloc[tr], y.iloc[tr])
        y_test = y.iloc[te]
        majority = int(y.iloc[tr].mean() >= 0.5)
        rows.append({
            "symbol": symbol,
            "xgboost": accuracy_score(y_test, model.predict(X.iloc[te])),
            "majority": accuracy_score(y_test, np.full(len(te), majority)),
            "persistence": accuracy_score(y_test, df["now_high"].iloc[te]),
        })
    return pd.DataFrame(rows)


def main() -> None:
    results = pd.concat([evaluate(s) for s in config.SYMBOLS], ignore_index=True)
    summary = results.groupby("symbol")[["xgboost", "majority", "persistence"]].mean().round(3)
    print("\nVolatility regime: mean walk-forward accuracy (5 folds):\n")
    print(summary)
    print("\nOverall mean:\n")
    print(summary.mean().round(3))


if __name__ == "__main__":
    main()