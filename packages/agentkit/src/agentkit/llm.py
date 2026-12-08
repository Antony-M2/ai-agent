"""Dependency-free LLM call through each provider's OpenAI-compatible endpoint (with fallbacks).

Used by ``agentkit doctor`` and by agents that only need a single completion.
"""

from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from agentkit.adapters.common import openai_reasoning_effort
from agentkit.config import LLMConfig, Provider


class LLMError(RuntimeError):
    pass


def _retryable(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        if exc.response.status_code == 429 and "limit: 0" in exc.response.text:
            return False  # no quota at all for this model (e.g. free tier) - fall back instead
        return exc.response.status_code in (408, 429, 500, 502, 503, 504)
    return isinstance(exc, httpx.TransportError)


def _call(config: LLMConfig, model: str, messages: list[dict[str, Any]]) -> dict[str, Any]:
    payload: dict[str, Any] = {"model": model, "messages": messages}
    if config.max_tokens is not None:
        key = "max_completion_tokens" if config.provider is Provider.OPENAI else "max_tokens"
        payload[key] = config.max_tokens
    if config.temperature is not None:
        payload["temperature"] = config.temperature
    if effort := openai_reasoning_effort(config):
        payload["reasoning_effort"] = effort

    @retry(retry=retry_if_exception(_retryable), stop=stop_after_attempt(config.max_retries + 1),
           wait=wait_exponential(multiplier=2, min=2, max=30), reraise=True)
    def send() -> dict[str, Any]:
        response = httpx.post(
            config.base_url.rstrip("/") + "/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {config.require_key()}"},
            timeout=config.timeout,
        )
        response.raise_for_status()
        return response.json()

    return send()


def complete(prompt: str, config: LLMConfig, *, system: str | None = None) -> str:
    """Return the model's text reply; tries ``config.model`` then each fallback model."""
    return complete_with_model(prompt, config, system=system)[0]


def complete_with_model(prompt: str, config: LLMConfig, *, system: str | None = None) -> tuple[str, str]:
    """Like :func:`complete` but also returns the model that actually answered."""
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    errors = []
    for model in (config.model, *config.fallback_models):
        try:
            data = _call(config, model, messages)
            return data["choices"][0]["message"]["content"] or "", model
        except httpx.HTTPStatusError as exc:
            errors.append(f"{model}: HTTP {exc.response.status_code} {exc.response.text[:200]}")
        except httpx.HTTPError as exc:
            errors.append(f"{model}: {exc}")
    raise LLMError("All models failed:\n" + "\n".join(errors))
