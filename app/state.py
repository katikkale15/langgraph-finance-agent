from typing import Annotated, Any
from typing_extensions import TypedDict, NotRequired

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AppState(TypedDict):
    # Conversation
    messages: Annotated[list[AnyMessage], add_messages]
    user_query: str
    session_id: str
    user_id: str

    # Portfolio context
    portfolio_tickers: list[str]
    selected_ticker: str
    holdings_data: NotRequired[dict[str, Any]]
    portfolio_summary: NotRequired[str]

    # News + M&A
    news_data: NotRequired[list[dict[str, Any]]]
    news_summary: NotRequired[str]
    mergers_focus: NotRequired[bool]

    # Risk
    risk_data: NotRequired[dict[str, Any]]
    risk_summary: NotRequired[str]

    # Memory + LLM
    memory_context: NotRequired[str]
    final_answer: NotRequired[str]

    # Error handling
    error: NotRequired[str]


def get_initial_state(
    user_query: str,
    portfolio_tickers: list[str] | None = None,
    *,
    session_id: str = "default-session",
    user_id: str = "default-user",
    mergers_focus: bool = False,
) -> AppState:
    return AppState(
        messages=[],
        user_query=user_query,
        session_id=session_id,
        user_id=user_id,
        portfolio_tickers=portfolio_tickers or [],
        selected_ticker="",
        holdings_data={},
        portfolio_summary="",
        news_data=[],
        news_summary="",
        mergers_focus=mergers_focus,
        risk_data={},
        risk_summary="",
        memory_context="",
        final_answer="",
        error="",
    )
