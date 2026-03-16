# app/graph.py
from typing import Any

from langgraph.graph import StateGraph, END

from app.state import AppState
from app.agents.portfolio import run_portfolio_agent
from app.agents.news import run_news_agent
from app.agents.risk import run_risk_agent
from app.agents.memory import run_memory_fetch_agent, run_memory_store_agent
from app.services.llm_service import generate_answer


def run_llm_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: generate final answer using LLM.

    Reads:  portfolio_summary, news_summary, risk_summary,
            memory_context, user_query, mergers_focus
    Writes: final_answer
    """
    context = {
        "portfolio_summary": state.get("portfolio_summary", ""),
        "news_summary": state.get("news_summary", ""),
        "risk_summary": state.get("risk_summary", ""),
        "memory_context": state.get("memory_context", ""),
        "mergers_focus": state.get("mergers_focus", False),
    }

    final_answer = generate_answer(
        context=context,
        user_query=state.get("user_query", ""),
    )

    return {
        **state,
        "final_answer": final_answer,
    }


def build_graph() -> StateGraph:
    """
    Build and compile the LangGraph workflow.

    Flow:
    memory_fetch → portfolio → news → risk → llm → memory_store → END
    """
    graph = StateGraph(AppState)

    # Register all nodes
    graph.add_node("memory_fetch", run_memory_fetch_agent)
    graph.add_node("portfolio", run_portfolio_agent)
    graph.add_node("news", run_news_agent)
    graph.add_node("risk", run_risk_agent)
    graph.add_node("llm", run_llm_node)
    graph.add_node("memory_store", run_memory_store_agent)

    # Define edges (flow)
    graph.set_entry_point("memory_fetch")
    graph.add_edge("memory_fetch", "portfolio")
    graph.add_edge("portfolio", "news")
    graph.add_edge("news", "risk")
    graph.add_edge("risk", "llm")
    graph.add_edge("llm", "memory_store")
    graph.add_edge("memory_store", END)

    return graph.compile()


# Singleton compiled graph
finance_graph = build_graph()


def run_query(
    user_query: str,
    *,
    user_id: str = "default-user",
    session_id: str = "default-session",
    mergers_focus: bool = False,
) -> dict[str, Any]:
    """
    Main entry point for the finance assistant.

    Takes a user question, runs the full graph,
    returns the final state with answer.
    """
    from app.state import get_initial_state
    from app_config.settings import settings

    initial_state = get_initial_state(
        user_query=user_query,
        portfolio_tickers=settings.TICKERS,
        session_id=session_id,
        user_id=user_id,
        mergers_focus=mergers_focus,
    )

    result = finance_graph.invoke(initial_state)
    return result
