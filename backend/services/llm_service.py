"""Pluggable LLM provider: OpenAI / Anthropic / Ollama via env config."""
import json
import logging
from functools import lru_cache

import httpx

from config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Uniform interface for chat completion across providers."""

    def __init__(self) -> None:
        self.provider = settings.llm_provider

        if self.provider == "openai":
            from openai import OpenAI
            self._client = OpenAI(api_key=settings.openai_api_key)
        elif self.provider == "anthropic":
            from anthropic import Anthropic
            self._client = Anthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "ollama":
            self._client = None  # uses httpx directly
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        """Send a single-turn prompt and return the raw text response."""
        if self.provider == "openai":
            response = self._client.chat.completions.create(
                model=settings.openai_model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response.choices[0].message.content or ""

        if self.provider == "anthropic":
            response = self._client.messages.create(
                model=settings.anthropic_model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return "".join(
                block.text for block in response.content if block.type == "text"
            )

        if self.provider == "ollama":
            return self._complete_ollama(system_prompt, user_prompt, max_tokens)

        raise ValueError(f"Unknown LLM provider: {self.provider}")

    def _complete_ollama(self, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
        url = f"{settings.ollama_base_url}/api/chat"
        payload = {
            "model": settings.ollama_model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {"num_predict": max_tokens},
        }
        with httpx.Client(timeout=120.0) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
        return data.get("message", {}).get("content", "")

    def complete_json(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> dict:
        """
        Send a prompt expecting a JSON object response. Strips markdown
        code fences if the model wraps its output, and raises on invalid JSON.
        """
        raw = self.complete(system_prompt, user_prompt, max_tokens=max_tokens)
        cleaned = _strip_json_fences(raw)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            logger.error("LLM returned invalid JSON: %s", raw)
            raise ValueError(f"LLM did not return valid JSON: {exc}") from exc


def _strip_json_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # drop first line (```json or ```) and last line (```)
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    return LLMService()