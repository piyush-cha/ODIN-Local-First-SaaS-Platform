"""LLM provider abstraction and local Ollama client."""

from abc import ABC, abstractmethod
from functools import lru_cache

import httpx

from app.core.config import get_settings


class LLMProvider(ABC):
    """Interface for local or configurable chat-completion providers."""

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
    ) -> str:
        """Generate a completion from system and user messages."""


class OllamaLLMProvider(LLMProvider):
    """Local LLM inference via Ollama's /api/chat endpoint."""

    def __init__(self, base_url: str, model: str, timeout_seconds: float = 120.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
    ) -> str:
        payload: dict = {
            "model": self.model,
            "stream": False,
            "options": {"temperature": 0.0},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_mode:
            payload["format"] = "json"

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Return the configured local Ollama LLM provider."""
    settings = get_settings()
    return OllamaLLMProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
    )
