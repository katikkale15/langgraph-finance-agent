# app/agents/memory.py
from typing import Any

from app.services.memory_service import (
    retrieve_relevant_context,
    store_user_preference,
    get_memory_summary,
)


def run_memory_fetch_agent(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: fetch relevant memories BEFORE LLM call.

    Reads:  state['user_id'], state['user_query']
    Writes: state['memory_context']
    """
    try:
        user_id = state.get("user_id", "default-user")
        user_query = state.get("user_query", "")

        # Retrieve memories relevant to current query
        memories = retrieve_relevant_context(
            user_id=user_id,
            query=user_query,
            limit=3,
        )

        if memories:
            memory_lines = [
                f"- {mem.get('memory', '')}"
                for mem in memories
                if mem.get("memory")
            ]
            memory_context = "User preferences:\n" + "\n".join(memory_lines)
        else:
            memory_context = get_memory_summary(user_id)

        return {
            **state,
            "memory_context": memory_context,
        }

    except Exception as e:
        return {
            **state,
            "memory_context": "",
            "error": f"Memory fetch error: {str(e)}",
        }


def run_memory_store_agent(state: dict[str, Any]) -> dict[str, Any]:
    """
    LangGraph node: store useful context AFTER LLM responds.

    Reads:  state['user_id'], state['user_query'], state['final_answer']
    Writes: nothing new to state, just persists to Mem0
    """
    try:
        user_id = state.get("user_id", "default-user")
        user_query = state.get("user_query", "")
        final_answer = state.get("final_answer", "")

        # Only store if there's meaningful content
        if user_query and final_answer:
            summary = f"User asked: {user_query[:100]}"
            store_user_preference(user_id, summary)

        return state

    except Exception as e:
        return {
            **state,
            "error": f"Memory store error: {str(e)}",
        }
