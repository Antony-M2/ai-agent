"""Pydantic AI adapter."""

from __future__ import annotations

import os
from typing import Any

from agentkit.config import LLMConfig, Provider, Reasoning

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")  # no observability advert on stdout


def _model(config: LLMConfig, name: str) -> Any:
    key = config.require_key()
    match config.provider:
        case Provider.GEMINI:
            from pydantic_ai.models.google import GoogleModel
            from pydantic_ai.providers.google import GoogleProvider

            return GoogleModel(name, provider=GoogleProvider(api_key=key))
        case Provider.ANTHROPIC:
            from pydantic_ai.models.anthropic import AnthropicModel
            from pydantic_ai.providers.anthropic import AnthropicProvider

            return AnthropicModel(name, provider=AnthropicProvider(api_key=key))
        case Provider.GROQ:
            from pydantic_ai.models.groq import GroqModel
            from pydantic_ai.providers.groq import GroqProvider

            return GroqModel(name, provider=GroqProvider(api_key=key))
        case Provider.OPENAI | Provider.XAI:
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            return OpenAIChatModel(name, provider=OpenAIProvider(base_url=config.base_url, api_key=key))
    raise ValueError(config.provider)


def model(config: LLMConfig) -> Any:
    """Model (wrapped in ``FallbackModel`` when fallbacks are configured)."""
    primary = _model(config, config.model)
    if not config.fallback_models:
        return primary
    from pydantic_ai.models.fallback import FallbackModel

    return FallbackModel(primary, *(_model(config, m) for m in config.fallback_models))


def model_settings(config: LLMConfig) -> dict[str, Any]:
    settings: dict[str, Any] = {"timeout": config.timeout}
    if config.max_tokens is not None:
        settings["max_tokens"] = config.max_tokens
    if config.temperature is not None:
        settings["temperature"] = config.temperature
    if config.reasoning is not Reasoning.DEFAULT:
        settings["thinking"] = False if config.reasoning is Reasoning.NONE else config.reasoning.value
    return settings
