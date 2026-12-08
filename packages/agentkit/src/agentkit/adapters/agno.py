"""Agno adapter."""

from __future__ import annotations

from typing import Any

from agentkit.adapters.common import gemini_thinking_budget
from agentkit.config import LLMConfig, Provider


def model(config: LLMConfig, name: str | None = None) -> Any:
    name = name or config.model
    common: dict[str, Any] = {
        "id": name,
        "api_key": config.require_key(),
        "retries": config.max_retries,
        "exponential_backoff": True,
        "timeout": config.timeout,
    }
    if config.temperature is not None:
        common["temperature"] = config.temperature
    match config.provider:
        case Provider.GEMINI:
            from agno.models.google import Gemini

            if config.max_tokens is not None:
                common["max_output_tokens"] = config.max_tokens
            if (budget := gemini_thinking_budget(config)) is not None:
                common["thinking_budget"] = budget
            return Gemini(**common)
        case Provider.OPENAI:
            from agno.models.openai import OpenAIChat

            return OpenAIChat(max_completion_tokens=config.max_tokens, **common)
        case Provider.ANTHROPIC:
            from agno.models.anthropic import Claude

            return Claude(max_tokens=config.max_tokens or 8192, **common)
        case Provider.GROQ:
            from agno.models.groq import Groq

            return Groq(max_tokens=config.max_tokens, **common)
        case Provider.XAI:
            from agno.models.xai import xAI

            return xAI(max_tokens=config.max_tokens, **common)
    raise ValueError(config.provider)


def fallback_models(config: LLMConfig) -> list[Any]:
    return [model(config, m) for m in config.fallback_models]


def agent_kwargs(config: LLMConfig) -> dict[str, Any]:
    """Common ``Agent`` / ``Team`` kwargs: model, fallback models, and telemetry off."""
    return {"model": model(config), "fallback_models": fallback_models(config) or None, "telemetry": False}
