"""Microsoft Agent Framework adapter (OpenAI-compatible Chat Completions client)."""

from __future__ import annotations

from typing import Any

from agentkit.config import LLMConfig


def chat_client(config: LLMConfig) -> Any:
    from agent_framework.openai import OpenAIChatCompletionClient
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        base_url=config.base_url, api_key=config.require_key(),
        max_retries=config.max_retries, timeout=config.timeout,
    )
    return OpenAIChatCompletionClient(model=config.model, async_client=client)


def default_options(config: LLMConfig) -> dict[str, Any]:
    options: dict[str, Any] = {}
    if config.temperature is not None:
        options["temperature"] = config.temperature
    if config.max_tokens is not None:
        options["max_tokens"] = config.max_tokens
    return options
