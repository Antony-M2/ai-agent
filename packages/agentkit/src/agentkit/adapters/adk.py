"""Google Agent Development Kit (ADK) adapter."""

from __future__ import annotations

import functools
import logging
from dataclasses import dataclass, field
from typing import Any

from agentkit.adapters.common import gemini_thinking_budget
from agentkit.config import LLMConfig, Provider

log = logging.getLogger(__name__)


def model(config: LLMConfig) -> Any:
    """Model for ``config`` - wrapped in a fallback LLM when ``config.fallback_models`` is set."""
    primary = _model(config, config.model)
    if not config.fallback_models:
        return primary
    return _fallback_class()(model=config.model,
                             candidates=[primary, *(_model(config, m) for m in config.fallback_models)])


def _model(config: LLMConfig, name: str) -> Any:
    """Native Gemini for Google, LiteLLM for everything else (the ADK-recommended path)."""
    if config.provider is Provider.GEMINI:
        from google.adk.models import Gemini
        from google.genai import types

        retry = types.HttpRetryOptions(attempts=config.max_retries + 1, initial_delay=2, max_delay=60)
        return Gemini(model=name, client_kwargs={"api_key": config.require_key()}, retry_options=retry)
    from google.adk.models.lite_llm import LiteLlm

    return LiteLlm(model=config.litellm_name(name), api_key=config.require_key(), num_retries=config.max_retries)


@functools.cache
def _fallback_class() -> type:
    from google.adk.models import BaseLlm

    class FallbackLlm(BaseLlm):
        """Tries each candidate in order; moves on if a call fails before its first response chunk."""

        candidates: list[BaseLlm]

        async def generate_content_async(self, llm_request: Any, stream: bool = False) -> Any:
            for i, candidate in enumerate(self.candidates):
                llm_request.model = candidate.model
                responses = candidate.generate_content_async(llm_request, stream=stream)
                try:
                    first = await anext(responses)
                except StopAsyncIteration:
                    return
                except Exception as exc:
                    if i == len(self.candidates) - 1:
                        raise
                    log.warning("%s failed (%.120s); falling back to %s", candidate.model, exc,
                                self.candidates[i + 1].model)
                    continue
                yield first
                async for response in responses:
                    yield response
                return

    return FallbackLlm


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


@dataclass
class AdkRun:
    """Outcome of :func:`run_agent`."""

    replies: list[tuple[str, str]] = field(default_factory=list)  # (author, text) of each final model response
    state: dict[str, Any] = field(default_factory=dict)  # session state after the run (output_key values)
    authors: list[str] = field(default_factory=list)  # agents that produced events, in order (shows transfers)

    @property
    def text(self) -> str:
        return self.replies[-1][1] if self.replies else "(no response)"


async def run_agent(agent: Any, prompt: str, *, app_name: str, user_id: str = "user") -> AdkRun:
    """Run an ADK agent once with an in-memory session and collect replies, state and the agent trail."""
    from google.adk.runners import InMemoryRunner
    from google.genai import types

    runner = InMemoryRunner(agent=agent, app_name=app_name)
    result = AdkRun()
    try:
        session = await runner.session_service.create_session(app_name=app_name, user_id=user_id)
        message = types.Content(role="user", parts=[types.Part(text=prompt)])
        async for event in runner.run_async(user_id=user_id, session_id=session.id, new_message=message):
            if event.author != "user" and (not result.authors or result.authors[-1] != event.author):
                result.authors.append(event.author)
            if event.is_final_response() and event.content and event.content.parts:
                text = "".join(p.text or "" for p in event.content.parts if not getattr(p, "thought", False))
                if text.strip():
                    result.replies.append((event.author, text))
        final = await runner.session_service.get_session(app_name=app_name, user_id=user_id, session_id=session.id)
        result.state = dict(final.state) if final else {}
        return result
    finally:
        await runner.close()
