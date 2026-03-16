# app/services/memory_service.py
from typing import Any

from mem0 import Memory
from app_config.settings import settings


def get_memory_client() -> Memory:
    return Memory.from_config({
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": "finance_memory",
                "embedding_model_dims": 768,
                "path": str(settings.DATA_DIR / "mem0" / "qdrant"),
            },
        },
        "llm": {
            "provider": "ollama",
            "config": {
                "model": "llama3.2",
                "ollama_base_url": settings.OLLAMA_BASE_URL,
            },
        },
        "embedder": {
            "provider": "ollama",
            "config": {
                "model": "nomic-embed-text",
                "ollama_base_url": settings.OLLAMA_BASE_URL,
                "embedding_dims": 768,
            },
        },
    })


def store_user_preference(user_id: str, preference: str) -> bool:
    m = get_memory_client()
    result = m.add(preference, user_id=user_id)
    if isinstance(result, dict):
        return len(result.get("results", [])) > 0
    return bool(result)


def retrieve_relevant_context(
    user_id: str,
    query: str,
    limit: int = 3,
) -> list[dict[str, Any]]:
    m = get_memory_client()
    response = m.search(query=query, user_id=user_id, limit=limit)

    if isinstance(response, dict):
        return response.get("results", [])
    return response or []


def get_memory_summary(user_id: str) -> str:
    m = get_memory_client()
    response = m.get_all(user_id=user_id)

    if isinstance(response, dict):
        all_memories = response.get("results", [])
    elif isinstance(response, list):
        all_memories = response
    else:
        all_memories = []

    if not all_memories:
        return "No stored preferences."

    summaries = [
        mem.get("memory", "")[:100]
        for mem in all_memories[:3]
        if mem.get("memory")
    ]
    return "; ".join(summaries) if summaries else "No stored preferences."
