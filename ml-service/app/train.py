"""Walk-forward evaluation of XGBoost vs simple baselines.

Run from ml-service:  python -m app.train
"""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import TimeSeriesSplit
from xgboost import XGBClassifier

from app import config
from app.features import FEATURE_COLS


def load(symbol: str) -> pd.DataFrame:
    path = config.PROCESSED_DIR / f"{symbol}.csv"
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return df.dropna(subset=FEATURE_COLS + ["target"])


def evaluate(symbol: str) -> pd.DataFrame:
    df = load(symbol)
    X, y = df[FEATURE_COLS], df["target"].astype(int)
    splitter = TimeSeriesSplit(n_splits=5, gap=1)  # always train on past, test on future
    rows = []
    for fold, (tr, te) in enumerate(splitter.split(X), start=1):
        model = XGBClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, eval_metric="logloss",
        )
        model.fit(X.iloc[tr], y.iloc[tr])
        y_test = y.iloc[te]

        majority = int(y.iloc[tr].mean() >= 0.5)           # baseline 1: always predict the common class
        prev_dir = (X["ret_1"].iloc[te] > 0).astype(int)   # baseline 2: tomorrow = same as today

        rows.append({
            "symbol": symbol,
            "fold": fold,
            "xgboost": accuracy_score(y_test, model.predict(X.iloc[te])),
            "majority": accuracy_score(y_test, np.full(len(te), majority)),
            "prev_day": accuracy_score(y_test, prev_dir),
        })
    return pd.DataFrame(rows)


def main() -> None:
    results = pd.concat([evaluate(s) for s in config.SYMBOLS], ignore_index=True)
    summary = results.groupby("symbol")[["xgboost", "majority", "prev_day"]].mean().round(3)
    print("\nMean walk-forward accuracy (5 folds):\n")
    print(summary)
    print("\nOverall mean:\n")
    print(summary.mean().round(3))


if __name__ == "__main__":
    main()
    