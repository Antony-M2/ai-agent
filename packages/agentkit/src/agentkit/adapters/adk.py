"""Google Agent Development Kit (ADK) adapter."""

from __future__ import annotations

from typing import Any

from agentkit.adapters.common import gemini_thinking_budget
from agentkit.config import LLMConfig, Provider


def model(config: LLMConfig) -> Any:
    """Native Gemini for Google, LiteLLM for everything else (the ADK-recommended path)."""
    if config.provider is Provider.GEMINI:
        from google.adk.models import Gemini
        from google.genai import types

        retry = types.HttpRetryOptions(attempts=config.max_retries + 1, initial_delay=2, max_delay=60)
        return Gemini(model=config.model, client_kwargs={"api_key": config.require_key()}, retry_options=retry)
    from google.adk.models.lite_llm import LiteLlm

    return LiteLlm(model=config.litellm_model, api_key=config.require_key(), num_retries=config.max_retries)


def generate_content_config(config: LLMConfig) -> Any:
    from google.genai import types

    kwargs: dict[str, Any] = {}
    if config.temperature is not None:
        kwargs["temperature"] = config.temperature
    if config.max_tokens is not None:
        kwargs["max_output_tokens"] = config.max_tokens
    if (budget := gemini_thinking_budget(config)) is not None:
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=budget)
    return types.GenerateContentConfig(**kwargs)
