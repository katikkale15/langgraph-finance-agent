# app/services/breeze_service.py
from __future__ import annotations

from typing import Any

from breeze_connect import BreezeConnect
from app_config.settings import settings


def get_breeze_client() -> BreezeConnect:
    """Return an authenticated Breeze client."""
    client = BreezeConnect(api_key=settings.BREEZE_API_KEY)
    client.generate_session(
        api_secret=settings.BREEZE_SECRET_KEY,
        session_token=settings.BREEZE_SESSION_TOKEN,
    )
    return client


def fetch_holdings() -> dict[str, Any]:
    """
    Fetch current demat holdings from Breeze.
    
    Returns stable structure so agents don't depend on raw Breeze format.
    """
    client = get_breeze_client()
    raw = client.get_demat_holdings()
    
    # Normalize for our app state
    return {
        "timestamp": "now",
        "raw": raw,
        "tickers": [],
        "total_value": 0,
        "summary": "No holdings data available",
    }


def fetch_portfolio_quote(ticker: str) -> dict[str, Any]:
    """
    Fetch current quote for a specific ticker.
    
    Used when user asks about one stock specifically.
    """
    client = get_breeze_client()
    raw = client.get_quotes(symbol_code=ticker)
    
    return {
        "ticker": ticker,
        "raw": raw,
        "ltp": raw[0]["ltp"] if raw else 0,
        "change_pct": raw[0]["change"] if raw else 0,
    }
