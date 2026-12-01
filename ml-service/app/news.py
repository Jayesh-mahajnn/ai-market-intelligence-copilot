"""Fetch recent news headlines from Google News RSS (free, no API key).

Run from ml-service:  python -m app.news
"""
import logging
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

import pandas as pd # type: ignore
from app import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("news")

QUERIES = {
    "RELIANCE.NS": "Reliance Industries share",
    "TCS.NS": "TCS Tata Consultancy Services share",
    "INFY.NS": "Infosys share",
    "HDFCBANK.NS": "HDFC Bank share",
    "ICICIBANK.NS": "ICICI Bank share",
    "BAJFINANCE.NS": "Bajaj Finance share",
}

KEYWORDS = {
    "RELIANCE.NS": ["reliance"],
    "TCS.NS": ["tcs", "tata consultancy"],
    "INFY.NS": ["infosys", "infy"],
    "HDFCBANK.NS": ["hdfc bank"],
    "ICICIBANK.NS": ["icici bank"],
    "BAJFINANCE.NS": ["bajaj finance", "bajaj fin"],
}
COLUMNS = ["symbol", "published_at", "source", "title", "url"]


def build_url(query: str) -> str:
    q = urllib.parse.quote(f"{query} when:7d")
    return f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"


def parse_rss(xml_text: str, symbol: str) -> pd.DataFrame:
    root = ET.fromstring(xml_text)
    rows = []
    for item in root.iter("item"):
        pub = item.findtext("pubDate")
        rows.append({
            "symbol": symbol,
            "published_at": parsedate_to_datetime(pub) if pub else None,
            "source": (item.findtext("source") or "").strip(),
            "title": (item.findtext("title") or "").strip(),
            "url": (item.findtext("link") or "").strip(),
        })
    return pd.DataFrame(rows, columns=COLUMNS)


def fetch_news(symbol: str) -> pd.DataFrame:
    req = urllib.request.Request(build_url(QUERIES[symbol]), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_text = resp.read().decode("utf-8")
    df = parse_rss(xml_text, symbol)
    df = df.drop_duplicates(subset="title").sort_values("published_at", ascending=False)
    pattern = "|".join(KEYWORDS[symbol])
    # keep only headlines that actually mention the company
    return df[df["title"].str.lower().str.contains(pattern, regex=True)]

def main() -> None:
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    for symbol in config.SYMBOLS:
        try:
            df = fetch_news(symbol)
            df.to_csv(config.RAW_DIR / f"news_{symbol}.csv", index=False)
            log.info("%s: %d headlines saved", symbol, len(df))
            for title in df["title"].head(2):
                print("   -", title)
        except Exception as exc:
            log.error("%s failed: %s", symbol, exc)


if __name__ == "__main__":
    main()