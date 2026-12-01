"""ML service API. Run from ml-service:  uvicorn app.main:app --reload --port 8000"""
from fastapi import FastAPI, HTTPException

from app import config
from app.risk import compute_risk, load_processed
from app.sentiment import load_summary

app = FastAPI(
    title="AI Market Intelligence Copilot - ML Service",
    description="Educational project. Not financial advice.",
    version="0.1.0",    
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/symbols")
def symbols() -> dict:
    return {"symbols": config.SYMBOLS}


@app.get("/risk/{symbol}")
def risk(symbol: str) -> dict:
    # Only allow known symbols: this also blocks path tricks like ../../secret
    if symbol not in config.SYMBOLS:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {symbol}")
    try:
        result = compute_risk(load_processed(symbol))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return {"symbol": symbol, **result, "disclaimer": "Educational, not financial advice."}

@app.get("/sentiment/{symbol}")
def sentiment(symbol: str) -> dict:
    if symbol not in config.SYMBOLS:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {symbol}")
    try:
        result = load_summary(symbol)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return {"symbol": symbol, **result, "disclaimer": "Educational, not financial advice."}