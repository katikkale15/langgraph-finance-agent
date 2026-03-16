# app/services/news_service.py
from __future__ import annotations

from typing import Any, Iterable

import requests

from app_config.settings import settings

BASE_URL = "https://newsdata.io/api/1/news"


def _request_news(params: dict[str, Any]) -> list[dict[str, Any]]:
    """Internal helper to call NewsData API and return `results` list."""
    merged = {
        "apikey": settings.NEWS_DATA_API_KEY,
        "language": "en",
        **params,
    }

    resp = requests.get(BASE_URL, params=merged, timeout=20)
    data = resp.json()
    return data.get("results", []) or []


def fetch_company_news(
    query: str,
    *,
    page_size: int = 20,
) -> list[dict[str, Any]]:
    """
    General company/market news search.

    Uses the `q` parameter so NewsData searches the whole article
    for the keyword or phrase. [web:355][web:314][web:354]
    """
    results = _request_news({"q": query})
    return results[:page_size]


def _build_ma_query(base_terms: Iterable[str] | None = None) -> str:
    """
    Build a mergers & acquisitions‑focused query string.

    Uses OR between M&A keywords, optionally AND with base terms
    like company or sector names. [web:354][web:359]
    """
    ma_keywords = [
        "merger",
        "acquisition",
        "takeover",
        "buyout",
        "stake sale",
        "open offer",
        "strategic review",
        "deal talks",
        "M&A",
    ]

    ma_part = " OR ".join(f'"{k}"' for k in ma_keywords)

    if base_terms:
        base = " OR ".join(f'"{t}"' for t in base_terms)
        return f"({base}) AND ({ma_part})"

    return ma_part


def fetch_mergers_news_for_companies(
    companies: Iterable[str],
    *,
    page_size: int = 30,
) -> list[dict[str, Any]]:
    """
    Scan for M&A‑related news for given companies.

    Example: companies = ["Reliance Industries", "TCS"].
    The query becomes: (\"Reliance Industries\" OR \"TCS\") AND (\"merger\" OR ...). [web:354][web:355]
    """
    query = _build_ma_query(companies)
    results = _request_news({"q": query})
    return results[:page_size]


def fetch_global_mergers_news(
    *,
    page_size: int = 30,
) -> list[dict[str, Any]]:
    """
    Broad scan for global M&A news, not tied to your portfolio.

    Useful for discovering big upcoming deals in general. [web:355][web:356]
    """
    query = _build_ma_query()
    results = _request_news({"q": query})
    return results[:page_size]
