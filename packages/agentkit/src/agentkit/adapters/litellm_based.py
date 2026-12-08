"""Adapters for frameworks that route through LiteLLM: CrewAI, smolagents, DSPy."""

from __future__ import annotations

import logging
import os
from collections.abc import Callable
from typing import Any

from agentkit.adapters.common import gemini_thinking_budget, openai_reasoning_effort
from agentkit.config import LLMConfig

log = logging.getLogger(__name__)


def _quiet_litellm() -> None:
    """Stop LiteLLM printing 'Give Feedback / Get Help' banners and raw errors before a fallback succeeds."""
    try:
        import litellm
    except ImportError:
        return
    litellm.suppress_debug_info = True


def _reasoning_kwargs(config: LLMConfig) -> dict[str, Any]:
    if (budget := gemini_thinking_budget(config)) is not None:
        return {"thinking": {"type": "enabled", "budget_tokens": budget}} if budget else {"reasoning_effort": "disable"}
    if effort := openai_reasoning_effort(config):
        return {"reasoning_effort": effort}
    return {}


def _crewai_env() -> None:
    """Opt out of CrewAI's anonymous telemetry and the interactive trace-viewer prompt (set before import)."""
    for key, value in (("CREWAI_DISABLE_TELEMETRY", "true"), ("CREWAI_DISABLE_TRACKING", "true"),
                       ("CREWAI_TRACING_ENABLED", "false"), ("OTEL_SDK_DISABLED", "true")):
        os.environ.setdefault(key, value)


def crewai_llm(config: LLMConfig, model: str | None = None) -> Any:
    _crewai_env()
    _quiet_litellm()
    from crewai import LLM

    kwargs: dict[str, Any] = {
        "model": config.litellm_name(model or config.model),
        "api_key": config.require_key(),
        "timeout": config.timeout,
        "max_retries": config.max_retries,
    }
    if config.temperature is not None:
        kwargs["temperature"] = config.temperature
    if config.max_tokens is not None:
        kwargs["max_tokens"] = config.max_tokens
    return LLM(**kwargs)


_RETRYABLE = ("429", "rate limit", "resource_exhausted", "quota", "503", "overloaded", "unavailable", "500",
              "502", "504", "timeout", "timed out", "high demand")


def crewai_kickoff(config: LLMConfig, make_crew: Callable[[Any], Any], inputs: dict[str, Any]) -> Any:
    """Kick off a crew built by ``make_crew(llm)``; on rate limits / overload rebuild it with the next model.

    CrewAI has no per-call model fallback, so the whole crew is retried with ``config.fallback_models`` in turn.
    """
    models = [config.model, *config.fallback_models]
    # CrewAI logs every failed provider call (full error bodies) at ERROR before giving up; keep that quiet
    # unless LOG_LEVEL asks for detail. A final failure still raises.
    quiet = os.environ.get("LOG_LEVEL", "WARNING").upper() not in {"DEBUG", "INFO"}
    for i, name in enumerate(models):
        if quiet:
            logging.disable(logging.ERROR)
        try:
            return make_crew(crewai_llm(config, name)).kickoff(inputs=inputs)
        except Exception as exc:
            message = str(exc).lower()
            if i == len(models) - 1 or not any(marker in message for marker in _RETRYABLE):
                raise
            failure = exc
        finally:
            logging.disable(logging.NOTSET)
        log.warning("crew failed on %s (%.120s); retrying with %s", name, failure, models[i + 1])
    raise AssertionError


def smolagents_model(config: LLMConfig) -> Any:
    _quiet_litellm()
    from smolagents import LiteLLMModel

    kwargs: dict[str, Any] = {"num_retries": config.max_retries, "timeout": config.timeout}
    if config.temperature is not None:
        kwargs["temperature"] = config.temperature
    if config.max_tokens is not None:
        kwargs["max_tokens"] = config.max_tokens
    if config.fallback_models:
        kwargs["fallbacks"] = [config.litellm_name(m) for m in config.fallback_models]
    kwargs.update(_reasoning_kwargs(config))
    return LiteLLMModel(model_id=config.litellm_model, api_key=config.require_key(), **kwargs)


def dspy_lm(config: LLMConfig) -> Any:
    _quiet_litellm()
    import dspy

    kwargs: dict[str, Any] = {"num_retries": config.max_retries, "timeout": config.timeout}
    if config.fallback_models:
        kwargs["fallbacks"] = [config.litellm_name(m) for m in config.fallback_models]
    return dspy.LM(
        config.litellm_model,
        api_key=config.require_key(),
        temperature=config.temperature,
        max_tokens=config.max_tokens,
        **kwargs,
    )


def smolagents_tools(*fns: Any) -> list[Any]:
    """Wrap plain agentkit tools as smolagents ``Tool`` objects (errors returned as data, not raised)."""
    from smolagents import tool

    from agentkit.tools import safe

    return [tool(safe(fn)) for fn in fns]


def smolagents_verbosity() -> Any:
    """``SMOLAGENTS_VERBOSITY`` = 0 (off, default) .. 2 (debug): show the agent's steps and generated code."""
    from smolagents import LogLevel

    from agentkit.config import env

    return LogLevel(int(env("SMOLAGENTS_VERBOSITY", "0")))


def crewai_tools(*fns: Any) -> list[Any]:
    """Wrap plain agentkit tools as CrewAI tools (errors returned as data, not raised)."""
    _crewai_env()
    from crewai.tools import tool

    from agentkit.tools import safe

    return [tool(safe(fn)) for fn in fns]
