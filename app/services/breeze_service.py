# # app/services/breeze_service.py
# from __future__ import annotations

# from typing import Any

# from breeze_connect import BreezeConnect
# from app_config.settings import settings


# def get_breeze_client() -> BreezeConnect:
#     """Return an authenticated Breeze client."""
#     client = BreezeConnect(api_key=settings.BREEZE_API_KEY)
#     client.generate_session(
#         api_secret=settings.BREEZE_SECRET_KEY,
#         session_token=settings.BREEZE_SESSION_TOKEN,
#     )
#     return client


# def fetch_holdings() -> dict[str, Any]:
#     """
#     Fetch current demat holdings from Breeze.
    
#     Returns stable structure so agents don't depend on raw Breeze format.
#     """
#     client = get_breeze_client()
#     raw = client.get_demat_holdings()
    
#     # Normalize for our app state
#     return {
#         "timestamp": "now",
#         "raw": raw,
#         "tickers": [],
#         "total_value": 0,
#         "summary": "No holdings data available",
#     }


# def fetch_portfolio_quote(ticker: str) -> dict[str, Any]:
#     """
#     Fetch current quote for a specific ticker.
    
#     Used when user asks about one stock specifically.
#     """
#     client = get_breeze_client()
#     raw = client.get_quotes(symbol_code=ticker)
    
#     return {
#         "ticker": ticker,
#         "raw": raw,
#         "ltp": raw[0]["ltp"] if raw else 0,
#         "change_pct": raw[0]["change"] if raw else 0,
#     }


from typing import Any
from datetime import datetime


MOCK_HOLDINGS = [
    {
        "stock_code": "RELIANCE",
        "quantity": "10",
        "average_price": "2450.00",
        "last_traded_price": "2510.75",
        "stock_name": "Reliance Industries Ltd",
        "exchange_code": "NSE",
    },
    {
        "stock_code": "TCS",
        "quantity": "5",
        "average_price": "3800.00",
        "last_traded_price": "3725.50",
        "stock_name": "Tata Consultancy Services",
        "exchange_code": "NSE",
    },
    {
        "stock_code": "INFY",
        "quantity": "8",
        "average_price": "1500.00",
        "last_traded_price": "1562.30",
        "stock_name": "Infosys Ltd",
        "exchange_code": "NSE",
    },
    {
        "stock_code": "HDFCBANK",
        "quantity": "15",
        "average_price": "1620.00",
        "last_traded_price": "1598.40",
        "stock_name": "HDFC Bank Ltd",
        "exchange_code": "NSE",
    },
    {
        "stock_code": "WIPRO",
        "quantity": "20",
        "average_price": "420.00",
        "last_traded_price": "448.90",
        "stock_name": "Wipro Ltd",
        "exchange_code": "NSE",
    },
]


def fetch_holdings() -> dict[str, Any]:
    """
    Return mock portfolio holdings.
    Replace with real Breeze call when API key is ready:
        client = get_breeze_client()
        raw = client.get_demat_holdings()
    """
    return {
        "timestamp": datetime.now().isoformat(),
        "raw": {"Success": MOCK_HOLDINGS, "Status": 200},
        "tickers": [h["stock_code"] for h in MOCK_HOLDINGS],
        "total_value": sum(
            float(h["last_traded_price"]) * float(h["quantity"])
            for h in MOCK_HOLDINGS
        ),
        "summary": f"{len(MOCK_HOLDINGS)} holdings in mock portfolio",
        "is_mock": True,
    }


def fetch_portfolio_quote(ticker: str) -> dict[str, Any]:
    """
    Return mock quote for a specific ticker.
    Replace with real Breeze call when API is ready.
    """
    for h in MOCK_HOLDINGS:
        if h["stock_code"] == ticker.upper():
            ltp = float(h["last_traded_price"])
            avg = float(h["average_price"])
            change_pct = ((ltp - avg) / avg) * 100
            return {
                "ticker": ticker,
                "ltp": ltp,
                "change_pct": round(change_pct, 2),
                "is_mock": True,
            }

    return {
        "ticker": ticker,
        "ltp": 0.0,
        "change_pct": 0.0,
        "is_mock": True,
        "error": f"{ticker} not found in mock portfolio",
    }