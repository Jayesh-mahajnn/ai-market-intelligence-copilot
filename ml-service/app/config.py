"""Central configuration, read from environment / .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / ".env")

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

SYMBOLS = [s.strip() for s in os.getenv(
    "SYMBOLS", "RELIANCE.NS,TCS.NS,INFY.NS,HDFCBANK.NS,ICICIBANK.NS,BAJFINANCE.NS"
).split(",") if s.strip()]
HISTORY_PERIOD = os.getenv("HISTORY_PERIOD", "5y")
DATABASE_URL = os.getenv("DATABASE_URL", "")
