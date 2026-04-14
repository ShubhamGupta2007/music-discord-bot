from __future__ import annotations

import asyncio
import os

try:
    # LangChain < 1.0
    from langchain.chains import ConversationChain
    from langchain.memory import ConversationBufferMemory
except ModuleNotFoundError:
    # LangChain >= 1.0 split these into langchain-classic
    from langchain_classic.chains import ConversationChain
    from langchain_classic.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI

from prompts import SYSTEM_PROMPT


class LLMRecommender:
    def __init__(self) -> None:
        api_key = (os.getenv("OPENAI_API_KEY") or "").strip().strip('"').strip("'")
        model = (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
        if not api_key:
            self._llm = None
            self._conversation = None
            return

        # Slight variance helps the 20% novelty rule without drifting off-vibe.
        self._llm = ChatOpenAI(model=model, api_key=api_key, temperature=0.85)
        self._conversation = ConversationChain(
            llm=self._llm,
            memory=ConversationBufferMemory(),
        )

    @property
    def available(self) -> bool:
        return self._llm is not None

    async def recommend(self, user_request: str, history: list[str], queue: list[str]) -> str:
        if self._llm is None or self._conversation is None:
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to .env to use !recommend.")

        history_text = ", ".join(history[-15:]) if history else "None"
        queue_text = ", ".join(queue[:15]) if queue else "None"
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"User: {user_request}\n"
            f"Recent listening history: {history_text}\n"
            f"Current queue: {queue_text}"
        )

        loop = asyncio.get_running_loop()

        def _invoke() -> str:
            return self._conversation.predict(input=prompt)

        return (await loop.run_in_executor(None, _invoke)).strip()
