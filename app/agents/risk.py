# app/agents/risk.py
from typing import Any


def _calculate_concentration(holdings: list[dict[str, Any]]) -> dict[str, float]:
    """Calculate each holding's % of total portfolio value."""
    values = {}
    for h in holdings:
        symbol = h.get("stock_code", "N/A")
        qty = float(h.get("quantity", 0) or 0)
        ltp = float(h.get("last_traded_price", 0) or 0)
        values[symbol] = qty * ltp

    total = sum(values.values())
    if total == 0:
        return {}

    return {symbol: round((val / total) * 100, 2) for symbol, val in values.items()}


def _classify_risk(concentration: dict[str, float]) -> str:
    """Classify portfolio concentration risk level."""
    if not concentration:
        return "UNKNOWN"

    max_weight = max(concentration.values())

    if max_weight > 40:
        return "HIGH"
    elif max_weight > 25:
        return "MEDIUM"
    else:
        return "LOW"


def run_risk_agent(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: assess portfolio risk.

    Reads:  state['holdings_data']
    Writes: state['risk_data'], state['risk_summary']
    """
    try:
        holdings_data = state.get("holdings_data", {})
        raw = holdings_data.get("raw", {})

        # Extract holdings list
        if isinstance(raw, dict):
            holding_list = raw.get("Success", []) or []
        elif isinstance(raw, list):
            holding_list = raw
        else:
            holding_list = []

        if not holding_list:
            return {
                **state,
                "risk_data": {},
                "risk_summary": "No holdings available for risk assessment.",
            }

        # 1. Concentration risk
        concentration = _calculate_concentration(holding_list)
        risk_level = _classify_risk(concentration)

        # 2. P&L analysis
        winners = []
        losers = []
        total_pnl = 0.0

        for h in holding_list:
            symbol = h.get("stock_code", "N/A")
            qty = float(h.get("quantity", 0) or 0)
            avg = float(h.get("average_price", 0) or 0)
            ltp = float(h.get("last_traded_price", avg) or avg)
            pnl = (ltp - avg) * qty
            pnl_pct = ((ltp - avg) / avg * 100) if avg else 0
            total_pnl += pnl

            if pnl >= 0:
                winners.append(f"{symbol} (+{pnl_pct:.1f}%)")
            else:
                losers.append(f"{symbol} ({pnl_pct:.1f}%)")

        # 3. Build risk summary
        concentration_lines = "\n".join(
            f"  {sym}: {pct:.1f}% of portfolio"
            for sym, pct in sorted(
                concentration.items(), key=lambda x: x[1], reverse=True
            )
        )

        risk_summary = f"""Portfolio Risk Assessment:
Risk Level: {risk_level}
Total P&L: ₹{total_pnl:+.2f}

Concentration:
{concentration_lines}

Winners: {', '.join(winners) if winners else 'None'}
Losers:  {', '.join(losers) if losers else 'None'}

{'⚠️ High concentration risk — consider diversifying.' if risk_level == 'HIGH' else ''}
{'⚡ Moderate concentration — monitor top holdings.' if risk_level == 'MEDIUM' else ''}
{'✅ Well diversified portfolio.' if risk_level == 'LOW' else ''}
""".strip()

        risk_data = {
            "risk_level": risk_level,
            "concentration": concentration,
            "total_pnl": round(total_pnl, 2),
            "winners": winners,
            "losers": losers,
        }

        return {
            **state,
            "risk_data": risk_data,
            "risk_summary": risk_summary,
        }

    except Exception as e:
        return {
            **state,
            "risk_data": {},
            "risk_summary": "Risk assessment unavailable.",
            "error": f"Risk agent error: {str(e)}",
        }
