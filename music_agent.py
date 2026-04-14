from __future__ import annotations

import asyncio
from typing import Optional

from llm_recommender import LLMRecommender

_default_recommender: Optional[LLMRecommender] = None


def _get_default_recommender() -> LLMRecommender:
    """Built lazily so dotenv can load before the API key is read."""
    global _default_recommender
    if _default_recommender is None:
        _default_recommender = LLMRecommender()
    return _default_recommender


async def get_recommendation(user_input: str) -> str:
    rec = _get_default_recommender()

    if not rec.available:
        return "LLM recommendations are not configured. Set OPENAI_API_KEY in .env."

    try:
        text = await rec.recommend(
            user_request=user_input,
            history=[],
            queue=[]
        )
    except Exception as exc:
        return f"Recommendation failed: {exc}"

    if not text:
        return "I couldn't generate a recommendation right now."

    return text