from __future__ import annotations

import asyncio
import logging
import re
import time
from collections.abc import Awaitable, Callable

from agentkit.config import LLMConfig, Provider, Reasoning

log = logging.getLogger("agentkit")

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


_RETRY_IN = re.compile(
    r"retry in (?:(?P<h>\d+)h)?(?:(?P<m>\d+)m(?!s))?(?:(?P<v>[\d.]+)(?P<u>ms|s))?", re.IGNORECASE
)


def is_rate_limited(exc: BaseException) -> bool:
    """True for a provider's rate-limit or quota error (HTTP 429), whatever SDK raised it."""
    if getattr(exc, "status_code", None) == 429 or getattr(exc, "code", None) == 429:
        return True
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text or "rate limit" in text.lower()


def retry_after_seconds(exc: BaseException, default: float = 20.0) -> float:
    """The wait the provider asked for ("Please retry in 8.4s", "... in 1h50m20s"), else ``default``."""
    match = _RETRY_IN.search(str(exc))
    if not match or not any(match.group(g) for g in ("h", "m", "v")):
        return default
    seconds = int(match.group("h") or 0) * 3600 + int(match.group("m") or 0) * 60
    if value := match.group("v"):
        seconds += float(value) / (1000 if match.group("u").lower() == "ms" else 1)
    return seconds


def _rate_limit_wait(exc: BaseException, attempt: int, attempts: int, max_wait: float) -> float | None:
    """Seconds to wait before the next attempt, or ``None`` to give up (not a rate limit, out of attempts,
    or a long quota such as a daily one, where waiting would not help)."""
    if attempt == attempts or not is_rate_limited(exc):
        return None
    wanted = retry_after_seconds(exc)
    if wanted > max_wait:
        return None
    return max(wanted, 2.0) + 1.0


def call_with_rate_limit_retry[T](fn: Callable[[], T], *, what: str, attempts: int = 8, max_wait: float = 65.0) -> T:
    """Call ``fn``; on a rate-limit error wait as long as the provider asks (at least 2 s) and try again.

    Meant for per-minute quotas, such as Gemini's free-tier embeddings (100 texts a minute). Errors that ask
    for a wait longer than ``max_wait`` (a daily quota) are raised at once."""
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception as exc:
            wait = _rate_limit_wait(exc, attempt, attempts, max_wait)
            if wait is None:
                raise
            log.warning("%s: rate limited, waiting %.0f s (attempt %d of %d)", what, wait, attempt, attempts)
            time.sleep(wait)
    raise AssertionError("unreachable")


async def acall_with_rate_limit_retry[T](
    fn: Callable[[], Awaitable[T]], *, what: str, attempts: int = 8, max_wait: float = 65.0
) -> T:
    """Async version of :func:`call_with_rate_limit_retry`."""
    for attempt in range(1, attempts + 1):
        try:
            return await fn()
        except Exception as exc:
            wait = _rate_limit_wait(exc, attempt, attempts, max_wait)
            if wait is None:
                raise
            log.warning("%s: rate limited, waiting %.0f s (attempt %d of %d)", what, wait, attempt, attempts)
            await asyncio.sleep(wait)
    raise AssertionError("unreachable")
