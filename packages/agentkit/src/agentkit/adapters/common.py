from __future__ import annotations

from agentkit.config import LLMConfig, Provider, Reasoning

_GEMINI_BUDGET = {Reasoning.NONE: 0, Reasoning.LOW: 1024, Reasoning.MEDIUM: 8192, Reasoning.HIGH: 24576}


def gemini_thinking_budget(config: LLMConfig) -> int | None:
    """Gemini thinking budget in tokens (``None`` = model default)."""
    if config.provider is not Provider.GEMINI:
        return None
    return _GEMINI_BUDGET.get(config.reasoning)


def openai_reasoning_effort(config: LLMConfig) -> str | None:
    """``reasoning_effort`` for OpenAI-compatible APIs (``None`` = provider default)."""
    if config.reasoning is Reasoning.DEFAULT:
        return None
    if config.provider is Provider.ANTHROPIC:
        return None  # Claude uses adaptive thinking; effort is not set through this field
    if config.reasoning is Reasoning.NONE:
        return "none" if config.provider is Provider.GEMINI else "minimal"
    return config.reasoning.value


def sampling_kwargs(config: LLMConfig) -> dict[str, float | int]:
    """Only send parameters the user actually set (several models reject e.g. temperature)."""
    out: dict[str, float | int] = {}
    if config.temperature is not None:
        out["temperature"] = config.temperature
    if config.max_tokens is not None:
        out["max_tokens"] = config.max_tokens
    return out
