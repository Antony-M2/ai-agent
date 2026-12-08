"""Microsoft Agent Framework adapter (OpenAI-compatible Chat Completions client)."""

from __future__ import annotations

import logging
from typing import Any

from agentkit.config import LLMConfig, Provider

log = logging.getLogger(__name__)


def chat_client(config: LLMConfig) -> Any:
    from agent_framework.openai import OpenAIChatCompletionClient
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        base_url=config.base_url, api_key=config.require_key(),
        max_retries=config.max_retries, timeout=config.timeout,
    )
    if config.provider is Provider.GEMINI:
        preserve_thought_signatures(client)
    return OpenAIChatCompletionClient(model=config.model, async_client=client)


def preserve_thought_signatures(client: Any) -> None:
    """Make Gemini tool calling work through the OpenAI-compatible endpoint.

    Gemini thinking models return a ``thought_signature`` (in ``tool_calls[].extra_content``) that must be sent
    back with the assistant message on the next turn, otherwise the API answers HTTP 400. Agent Framework rebuilds
    messages without that field, so this wraps ``chat.completions.create`` to remember signatures by tool-call id
    and re-attach them to outgoing assistant messages.
    """
    completions = client.chat.completions
    original = completions.create
    signatures: dict[str, Any] = {}

    async def create(*args: Any, **kwargs: Any) -> Any:
        for message in kwargs.get("messages") or []:
            if isinstance(message, dict):
                for call in message.get("tool_calls") or []:
                    if isinstance(call, dict) and call.get("id") in signatures and "extra_content" not in call:
                        call["extra_content"] = signatures[call["id"]]
        response = await original(*args, **kwargs)
        for choice in getattr(response, "choices", None) or []:
            for call in getattr(choice.message, "tool_calls", None) or []:
                if extra := (call.model_extra or {}).get("extra_content"):
                    signatures[call.id] = extra
        return response

    completions.create = create


def default_options(config: LLMConfig) -> dict[str, Any]:
    options: dict[str, Any] = {}
    if config.temperature is not None:
        options["temperature"] = config.temperature
    if config.max_tokens is not None:
        options["max_tokens"] = config.max_tokens
    return options


def fallback_middleware(config: LLMConfig) -> list[Any]:
    """Chat middleware that retries a failed model call with the next fallback model (``options["model"]``)."""
    if not config.fallback_models:
        return []
    from agent_framework import ChatMiddleware

    models = [config.model, *config.fallback_models]

    class ModelFallbackMiddleware(ChatMiddleware):
        async def process(self, context: Any, call_next: Any) -> None:
            for i, name in enumerate(models):
                if i:
                    context.options = {**(context.options or {}), "model": name}
                try:
                    await call_next()
                    return
                except (TypeError, ValueError, AttributeError):
                    raise
                except Exception as exc:
                    if i == len(models) - 1:
                        raise
                    log.warning("%s failed (%.160s); falling back to %s", name, exc.__cause__ or exc, models[i + 1])

    return [ModelFallbackMiddleware()]


def agent_kwargs(config: LLMConfig) -> dict[str, Any]:
    """Common ``Agent`` kwargs: client, default options and the fallback middleware."""
    return {"client": chat_client(config), "default_options": default_options(config) or None,
            "middleware": fallback_middleware(config)}
