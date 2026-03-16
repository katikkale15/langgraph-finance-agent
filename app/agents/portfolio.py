# app/agents/portfolio.py
from typing import Any

from app.services.breeze_service import fetch_holdings
from app_config.settings import settings


def run_portfolio_agent(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: fetch holdings and produce portfolio summary.

    Reads: state['portfolio_tickers']
    Writes: state['holdings_data'], state['portfolio_summary']
    """
    try:
        # Fetch actual demat holdings from ICICI
        holdings = fetch_holdings()
        raw = holdings.get("raw", {})

        # Extract holdings list from Breeze response
        holding_list = []
        if isinstance(raw, dict):
            holding_list = raw.get("Success", []) or []
        elif isinstance(raw, list):
            holding_list = raw

        # Build portfolio summary text
        summary_lines = []
        total_value = 0.0

        for h in holding_list:
            symbol = h.get("stock_code", "N/A")
            qty = h.get("quantity", 0)
            avg_price = float(h.get("average_price", 0) or 0)
            current_price = float(h.get("last_traded_price", avg_price) or avg_price)
            value = current_price * float(qty or 0)
            total_value += value

            pnl = (current_price - avg_price) * float(qty or 0)
            pnl_pct = ((current_price - avg_price) / avg_price * 100) if avg_price else 0

            summary_lines.append(
                f"{symbol}: {qty} shares @ avg ₹{avg_price:.2f}, "
                f"LTP ₹{current_price:.2f}, "
                f"Value ₹{value:.2f}, "
                f"P&L ₹{pnl:.2f} ({pnl_pct:+.1f}%)"
            )

        # Also include watchlist tickers not in holdings
        watchlist = state.get("portfolio_tickers", settings.TICKERS)
        held_symbols = {h.get("stock_code", "") for h in holding_list}
        extra_tickers = [t for t in watchlist if t not in held_symbols]

        if extra_tickers:
            summary_lines.append(
                f"\nWatchlist (not held): {', '.join(extra_tickers)}"
            )

        portfolio_summary = (
            f"Portfolio ({len(holding_list)} holdings, "
            f"Total Value ₹{total_value:.2f}):\n"
            + "\n".join(summary_lines)
            if summary_lines
            else "No holdings found in ICICI Direct demat account."
        )

        return {
            **state,
            "holdings_data": holdings,
            "portfolio_summary": portfolio_summary,
        }

    except Exception as e:
        return {
            **state,
            "holdings_data": {},
            "portfolio_summary": "Portfolio data unavailable.",
            "error": f"Portfolio agent error: {str(e)}",
        }


def get_portfolio_tickers_from_holdings() -> list[str]:
    """
    Utility: extract ticker list from live Breeze holdings.

    Used to auto-populate state['portfolio_tickers'].
    """
    try:
        holdings = fetch_holdings()
        raw = holdings.get("raw", {})
        holding_list = raw.get("Success", []) or [] if isinstance(raw, dict) else raw
        return [h.get("stock_code", "") for h in holding_list if h.get("stock_code")]
    except Exception:
        return settings.TICKERS
