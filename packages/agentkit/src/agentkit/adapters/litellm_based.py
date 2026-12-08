"""Adapters for frameworks that route through LiteLLM: CrewAI, smolagents, DSPy."""

from __future__ import annotations

from typing import Any

from agentkit.adapters.common import gemini_thinking_budget, openai_reasoning_effort
from agentkit.config import LLMConfig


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


def crewai_llm(config: LLMConfig) -> Any:
    _quiet_litellm()
    from crewai import LLM

    kwargs: dict[str, Any] = {
        "model": config.litellm_model,
        "api_key": config.require_key(),
        "timeout": config.timeout,
        "max_retries": config.max_retries,
    }
    if config.temperature is not None:
        kwargs["temperature"] = config.temperature
    if config.max_tokens is not None:
        kwargs["max_tokens"] = config.max_tokens
    return LLM(**kwargs)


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
