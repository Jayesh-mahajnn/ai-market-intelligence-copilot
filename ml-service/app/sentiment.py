"""FinBERT sentiment scoring for news headlines.

Run from ml-service:  python -m app.sentiment
"""
import logging

import pandas as pd

from app import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sentiment")

MODEL_NAME = "ProsusAI/finbert"


def get_classifier():
    from transformers import pipeline  # imported here so unit tests do not need torch

    return pipeline("text-classification", model=MODEL_NAME, top_k=None, truncation=True)


def clean_title(title: str) -> str:
    """Remove the trailing ' - Source name' that Google News adds."""
    return pd.Series([title]).str.replace(r"\s+-\s+[^-]+$", "", regex=True).iloc[0]


def to_score(probs: list) -> dict:
    """probs: [{'label': 'positive', 'score': 0.8}, ...] for one headline."""
    p = {d["label"].lower(): float(d["score"]) for d in probs}
    label = max(p, key=p.get)
    return {
        "label": label,
        "score": round(p.get("positive", 0.0) - p.get("negative", 0.0), 4),  # -1 (bad) .. +1 (good)
        "confidence": round(p[label], 4),
    }


def score_headlines(titles: list, classifier) -> list:
    if not titles:
        return []
    return [to_score(o) for o in classifier(titles, batch_size=16)]


def score_symbol(symbol: str, classifier) -> pd.DataFrame:
    df = pd.read_csv(config.RAW_DIR / f"news_{symbol}.csv")
    df["clean_title"] = df["title"].map(clean_title)
    scores = score_headlines(df["clean_title"].tolist(), classifier)
    return pd.concat([df, pd.DataFrame(scores)], axis=1)


def main() -> None:
    classifier = get_classifier()
    for symbol in config.SYMBOLS:
        try:
            out = score_symbol(symbol, classifier)
            out.to_csv(config.PROCESSED_DIR / f"sentiment_{symbol}.csv", index=False)
            counts = out["label"].value_counts().to_dict()
            log.info("%s: %d headlines, mean score %.3f, %s",
                     symbol, len(out), out["score"].mean() if len(out) else 0.0, counts)
        except Exception as exc:
            log.error("%s failed: %s", symbol, exc)


if __name__ == "__main__":
    main()

def load_summary(symbol: str, top_n: int = 5) -> dict:
    """Read saved sentiment results (no model loading) and summarise them for the API."""
    path = config.PROCESSED_DIR / f"sentiment_{symbol}.csv"
    if not path.exists():
        raise FileNotFoundError(f"No sentiment data for {symbol}. Run: python -m app.sentiment")
    df = pd.read_csv(path).fillna("")
    if df.empty:
        raise ValueError(f"No headlines for {symbol}")
    df = df.sort_values("published_at", ascending=False)
    latest = df.head(top_n)[["published_at", "source", "clean_title", "label", "score"]]
    return {
        "headline_count": int(len(df)),
        "mean_score": round(float(df["score"].mean()), 3),
        "label_counts": {k: int(v) for k, v in df["label"].value_counts().items()},
        "latest": latest.to_dict(orient="records"),
    }    