"""
Minimal OpenAI-backed LLM service with graceful fallback.
Uses AsyncOpenAI so orchestrator can await calls without blocking.
"""

import os
from typing import Any, Dict, List, Optional

from openai import AsyncOpenAI


class LLMService:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        # Async client keeps connections pooled
        self.client = AsyncOpenAI(api_key=self.api_key) if self.api_key else None

    async def acall(self, messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """
        Call the LLM and return a dict with at least a `content` field.
        Falls back to a deterministic local echo when no API key is present.
        """
        temperature = kwargs.get("temperature", 0.35)
        max_tokens = kwargs.get("max_tokens", 512)

        if not self.client:
            # Fallback for air-gapped/dev environments
            last_user = messages[-1].get("content", "")
            return {"content": f"[offline-mock] {last_user}"}

        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return {"content": resp.choices[0].message.content}
        except Exception as e:  # pragma: no cover - defensive
            last_user = messages[-1].get("content", "")
            return {"content": f"[llm-error: {e}] {last_user}"}
