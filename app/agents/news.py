# app/agents/news.py
from typing import Any

from app.services.news_service import (
    fetch_company_news,
    fetch_mergers_news_for_companies,
    fetch_global_mergers_news,
)


def _format_articles(articles: list[dict[str, Any]], limit: int = 5) -> str:
    """Format raw articles into clean readable text."""
    if not articles:
        return "No articles found."

    lines = []
    for i, article in enumerate(articles[:limit], 1):
        title = article.get("title", "No title")
        source = article.get("source_id", "Unknown")
        date = article.get("pubDate", "")[:10]
        description = article.get("description", "") or ""
        description = description[:150].strip()

        lines.append(
            f"{i}. [{date}] {title} ({source})\n"
            f"   {description}"
        )

    return "\n\n".join(lines)


def run_news_agent(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: fetch and summarize news.

    Reads:  state['portfolio_tickers'], state['user_query'],
            state['mergers_focus']
    Writes: state['news_data'], state['news_summary']
    """
    try:
        tickers = state.get("portfolio_tickers", [])
        user_query = state.get("user_query", "")
        mergers_focus = state.get("mergers_focus", False)

        all_articles = []
        sections = []

        # 1. Fetch general news for portfolio tickers
        if tickers:
            ticker_query = " OR ".join(tickers)
            ticker_articles = fetch_company_news(ticker_query, page_size=10)
            all_articles.extend(ticker_articles)

            if ticker_articles:
                sections.append(
                    f"--- Portfolio News ---\n"
                    f"{_format_articles(ticker_articles, limit=5)}"
                )

        # 2. Fetch news relevant to user query
        if user_query and user_query.strip():
            query_articles = fetch_company_news(user_query, page_size=5)
            # Avoid duplicates
            seen_ids = {a.get("article_id") for a in all_articles}
            new_articles = [
                a for a in query_articles
                if a.get("article_id") not in seen_ids
            ]
            all_articles.extend(new_articles)

            if new_articles:
                sections.append(
                    f"--- Query-Specific News ---\n"
                    f"{_format_articles(new_articles, limit=3)}"
                )

        # 3. M&A scan if mergers_focus or query mentions M&A
        ma_keywords = ["merger", "acquisition", "takeover", "buyout", "m&a", "deal"]
        query_lower = user_query.lower()
        should_scan_ma = mergers_focus or any(k in query_lower for k in ma_keywords)

        if should_scan_ma:
            if tickers:
                ma_articles = fetch_mergers_news_for_companies(tickers, page_size=10)
            else:
                ma_articles = fetch_global_mergers_news(page_size=10)

            seen_ids = {a.get("article_id") for a in all_articles}
            new_ma = [
                a for a in ma_articles
                if a.get("article_id") not in seen_ids
            ]
            all_articles.extend(new_ma)

            if new_ma:
                sections.append(
                    f"--- M&A / Corporate Events ---\n"
                    f"{_format_articles(new_ma, limit=5)}"
                )

        # Build final summary
        news_summary = (
            "\n\n".join(sections)
            if sections
            else "No relevant news found."
        )

        return {
            **state,
            "news_data": all_articles,
            "news_summary": news_summary,
        }

    except Exception as e:
        return {
            **state,
            "news_data": [],
            "news_summary": "News unavailable.",
            "error": f"News agent error: {str(e)}",
        }
