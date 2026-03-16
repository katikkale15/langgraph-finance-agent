# app/services/llm_service.py
"""
Ollama LLM integration using langchain-ollama.

Takes structured context from other services and generates
the final user-facing answer.
"""

from typing import Any

from langchain_ollama import OllamaLLM
from app_config.settings import settings


def get_llm(model: str = "llama3.2") -> OllamaLLM:
    """
    Return Ollama LLM client.

    Uses your OLLAMA_BASE_URL from .env (defaults to localhost:11434).
    """
    return OllamaLLM(
        model=model,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0.1,  # Low for finance accuracy
    )


def generate_answer(
    context: dict[str, Any],
    user_query: str,
    *,
    model: str = "llama3.2",
) -> str:
    """
    Generate final answer from portfolio + news + memory context.

    context = {
        'portfolio_summary': '...',
        'news_summary': '...', 
        'memory_context': '...',
        ...
    }
    """
    llm = get_llm(model)

    prompt = _build_finance_prompt(context, user_query)
    response = llm.invoke(prompt)

    return response.strip()


def _build_finance_prompt(context: dict[str, Any], user_query: str) -> str:
    """Construct structured prompt for finance assistant."""
    
    # Build context sections
    sections = []

    if context.get("portfolio_summary"):
        sections.append(f"**Portfolio**: {context['portfolio_summary']}")

    if context.get("news_summary"):
        sections.append(f"**Recent News**: {context['news_summary']}")

    if context.get("mergers_focus") and context.get("news_summary"):
        sections.append("**Note**: Prioritize merger/acquisition developments.")

    if context.get("memory_context"):
        sections.append(f"**Your Preferences**: {context['memory_context']}")

    context_text = "\n\n".join(sections) if sections else "No additional context available."

    return f"""You are a finance assistant. Answer based only on the provided context and your knowledge.

Context:
{context_text}

User Question: {user_query}

Answer:"""
