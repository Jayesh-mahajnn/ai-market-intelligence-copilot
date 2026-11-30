import numpy as np
import pandas as pd

from app.features import FEATURE_COLS, build_features, rsi


def _sample(n=200):
    rng = np.random.default_rng(42)
    close = 100 + np.cumsum(rng.normal(0, 1, n))
    idx = pd.date_range("2024-01-01", periods=n, freq="B")
    return pd.DataFrame({"close": close, "volume": rng.integers(1_000, 5_000, n)}, index=idx)


def test_feature_columns_exist():
    out = build_features(_sample())
    for col in FEATURE_COLS + ["target"]:
        assert col in out.columns


def test_rsi_in_range():
    values = rsi(_sample()["close"]).dropna()
    assert ((values >= 0) & (values <= 100)).all()


def test_no_leakage_target_is_next_day():
    df = _sample()
    out = build_features(df)
    expected = float(df["close"].iloc[11] > df["close"].iloc[10])
    assert out["target"].iloc[10] == expected


def test_last_row_has_no_target():
    out = build_features(_sample())
    assert np.isnan(out["target"].iloc[-1])
