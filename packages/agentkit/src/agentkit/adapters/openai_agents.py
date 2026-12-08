"""OpenAI Agents SDK adapter: every provider through its OpenAI-compatible endpoint."""

from __future__ import annotations

from typing import Any

from agentkit.adapters.common import openai_reasoning_effort
from agentkit.config import LLMConfig, Provider


def model(config: LLMConfig, name: str | None = None) -> Any:
    """Chat Completions model for ``config``; wrapped in :class:`FallbackModel` when fallbacks exist."""
    if name is None and config.fallback_models:
        return _fallback_class()([_single(config, m) for m in (config.model, *config.fallback_models)])
    return _single(config, name or config.model)


def _single(config: LLMConfig, name: str) -> Any:
    from openai import AsyncOpenAI

    from agents import OpenAIChatCompletionsModel, set_tracing_disabled

    if config.provider is not Provider.OPENAI:
        set_tracing_disabled(True)  # traces are uploaded to OpenAI and need an OpenAI key
    client = AsyncOpenAI(
        base_url=config.base_url,
        api_key=config.require_key(),
        max_retries=config.max_retries,
        timeout=config.timeout,
    )
    return OpenAIChatCompletionsModel(model=name, openai_client=client)


def _fallback_class() -> type:
    from agents.models.interface import Model
    from openai import APIConnectionError, APIStatusError, APITimeoutError

    class FallbackModel(Model):
        """Tries each model in order on rate limits, overload, timeouts and unknown-model errors."""

        def __init__(self, models: list[Any]) -> None:
            self.models = models

        async def get_response(self, *args: Any, **kwargs: Any) -> Any:
            last: Exception | None = None
            for candidate in self.models:
                try:
                    return await candidate.get_response(*args, **kwargs)
                except (APIConnectionError, APITimeoutError) as exc:
                    last = exc
                except APIStatusError as exc:
                    if exc.status_code not in (404, 408, 429, 500, 502, 503, 504):
                        raise
                    last = exc
            assert last is not None
            raise last

        async def stream_response(self, *args: Any, **kwargs: Any) -> Any:
            async for event in self.models[0].stream_response(*args, **kwargs):
                yield event

    return FallbackModel


def __getattr__(name: str) -> Any:  # lazy: only import the Agents SDK when it is used
    if name == "FallbackModel":
        return _fallback_class()
    raise AttributeError(name)


def model_settings(config: LLMConfig, **extra: Any) -> Any:
    from agents import ModelSettings

    kwargs: dict[str, Any] = {"max_tokens": config.max_tokens, "temperature": config.temperature}
    if effort := openai_reasoning_effort(config):
        from openai.types.shared import Reasoning

        kwargs["reasoning"] = Reasoning(effort=effort)
    kwargs.update(extra)
    return ModelSettings(**{k: v for k, v in kwargs.items() if v is not None})
