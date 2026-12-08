"""Layered LLM configuration for every agent in the repository.

Precedence (lowest -> highest):

1. Built-in provider catalog (default model per tier, endpoint, key variable).
2. Global environment / ``.env`` file: ``LLM_PROVIDER``, ``LLM_TIER``, ``LLM_MODEL`` ...
3. Per-agent environment overrides: ``<AGENT>_LLM_PROVIDER``, ``<AGENT>_LLM_MODEL`` ...
   where ``<AGENT>`` is the agent slug upper-cased with ``-`` replaced by ``_``
   (``research-assistant`` -> ``RESEARCH_ASSISTANT_LLM_MODEL``).
4. Keyword arguments passed to :func:`get_llm_config` in code.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Provider(StrEnum):
    GEMINI = "gemini"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"
    XAI = "xai"


class Tier(StrEnum):
    """Capability / cost level. Agents pick a sensible default; users can override it."""

    LITE = "lite"  # cheapest + fastest, simple extraction / routing
    FAST = "fast"  # default for tool-calling agents
    BALANCED = "balanced"  # stronger model, still interactive
    REASONING = "reasoning"  # strongest model, deep multi-step reasoning


class Reasoning(StrEnum):
    """Provider-neutral thinking / reasoning effort."""

    DEFAULT = "default"  # let the provider decide
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class ProviderSpec:
    provider: Provider
    api_key_envs: tuple[str, ...]
    openai_base_url: str  # OpenAI-compatible endpoint (used by OpenAI-compatible clients)
    litellm_prefix: str  # prefix used by LiteLLM based frameworks (CrewAI, smolagents, DSPy, ADK)
    models: dict[Tier, str]
    fallbacks: tuple[str, ...] = ()
    docs_url: str = ""


CATALOG: dict[Provider, ProviderSpec] = {
    Provider.GEMINI: ProviderSpec(
        provider=Provider.GEMINI,
        api_key_envs=("GEMINI_API_KEY", "GOOGLE_API_KEY"),
        openai_base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        litellm_prefix="gemini",
        models={
            Tier.LITE: "gemini-3.5-flash-lite",
            Tier.FAST: "gemini-3.5-flash",
            Tier.BALANCED: "gemini-3.6-flash",
            Tier.REASONING: "gemini-pro-latest",
        },
        # Each Gemini model has its own free-tier daily quota, so a chain keeps agents running when one is
        # exhausted or overloaded. (gemini-2.5-* were retired on 2026-12-01 and are not used.)
        fallbacks=("gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.1-flash-lite", "gemma-4-31b-it"),
        docs_url="https://ai.google.dev/gemini-api/docs/models",
    ),
    Provider.OPENAI: ProviderSpec(
        provider=Provider.OPENAI,
        api_key_envs=("OPENAI_API_KEY",),
        openai_base_url="https://api.openai.com/v1",
        litellm_prefix="openai",
        models={
            Tier.LITE: "gpt-5.4-nano",
            Tier.FAST: "gpt-5.4-mini",
            Tier.BALANCED: "gpt-5.5",
            Tier.REASONING: "gpt-5.6",
        },
        fallbacks=("gpt-5.4-mini",),
        docs_url="https://platform.openai.com/docs/models",
    ),
    Provider.ANTHROPIC: ProviderSpec(
        provider=Provider.ANTHROPIC,
        api_key_envs=("ANTHROPIC_API_KEY",),
        openai_base_url="https://api.anthropic.com/v1/",
        litellm_prefix="anthropic",
        models={
            Tier.LITE: "claude-haiku-5-5",
            Tier.FAST: "claude-sonnet-5-5",
            Tier.BALANCED: "claude-opus-5-5",
            Tier.REASONING: "claude-opus-5-5",
        },
        fallbacks=("claude-sonnet-5-5",),
        docs_url="https://platform.claude.com/docs/en/about-claude/models/overview",
    ),
    Provider.GROQ: ProviderSpec(
        provider=Provider.GROQ,
        api_key_envs=("GROQ_API_KEY",),
        openai_base_url="https://api.groq.com/openai/v1",
        litellm_prefix="groq",
        models={
            Tier.LITE: "qwen/qwen3.8-27b",
            Tier.FAST: "openai/gpt-oss-120b",
            Tier.BALANCED: "openai/gpt-oss-120b",
            Tier.REASONING: "openai/gpt-oss-120b",
        },
        fallbacks=("qwen/qwen3.8-27b",),
        docs_url="https://console.groq.com/docs/models",
    ),
    Provider.XAI: ProviderSpec(
        provider=Provider.XAI,
        api_key_envs=("XAI_API_KEY",),
        openai_base_url="https://api.x.ai/v1",
        litellm_prefix="xai",
        models={
            Tier.LITE: "grok-4.20-non-reasoning",
            Tier.FAST: "grok-4.3",
            Tier.BALANCED: "grok-4.5",
            Tier.REASONING: "grok-4.7",
        },
        fallbacks=("grok-4.20-non-reasoning",),
        docs_url="https://docs.x.ai/docs/models",
    ),
}


def find_env_file(start: Path | None = None) -> Path | None:
    """Return ``AGENTKIT_ENV_FILE`` or the nearest ``.env`` walking up from ``start``/cwd."""
    explicit = os.environ.get("AGENTKIT_ENV_FILE")
    if explicit:
        return Path(explicit) if Path(explicit).is_file() else None
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        candidate = folder / ".env"
        if candidate.is_file():
            return candidate
    return None


def _split_csv(value: Any) -> Any:
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return value


class LLMSettings(BaseSettings):
    """Global settings read from ``LLM_*`` variables (and the provider key variables)."""

    model_config = SettingsConfigDict(env_prefix="LLM_", extra="ignore", env_file_encoding="utf-8")

    provider: Provider = Provider.GEMINI
    tier: Tier = Tier.FAST
    model: str | None = None
    fallback_models: list[str] | None = None
    temperature: float | None = None
    max_tokens: int | None = 4096
    timeout: float = 120.0
    max_retries: int = 2
    reasoning: Reasoning = Reasoning.DEFAULT
    base_url: str | None = None
    api_key: SecretStr | None = Field(default=None, description="Overrides the provider key variable.")

    @field_validator("fallback_models", mode="before")
    @classmethod
    def _csv(cls, value: Any) -> Any:
        return _split_csv(value)


@dataclass(frozen=True)
class LLMConfig:
    """Fully-resolved configuration consumed by the framework adapters."""

    provider: Provider
    model: str
    tier: Tier
    api_key: str | None
    base_url: str
    fallback_models: tuple[str, ...] = ()
    temperature: float | None = None
    max_tokens: int | None = 4096
    timeout: float = 120.0
    max_retries: int = 2
    reasoning: Reasoning = Reasoning.DEFAULT
    agent: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def spec(self) -> ProviderSpec:
        return CATALOG[self.provider]

    @property
    def litellm_model(self) -> str:
        return f"{self.spec.litellm_prefix}/{self.model}"

    def litellm_name(self, model: str) -> str:
        return f"{self.spec.litellm_prefix}/{model}"

    def require_key(self) -> str:
        if not self.api_key:
            names = " or ".join(self.spec.api_key_envs)
            raise MissingAPIKeyError(
                f"No API key for provider '{self.provider}'. Set {names} (or LLM_API_KEY) in .env"
            )
        return self.api_key

    def describe(self) -> dict[str, Any]:
        return {
            "agent": self.agent,
            "provider": self.provider.value,
            "tier": self.tier.value,
            "model": self.model,
            "fallback_models": list(self.fallback_models),
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "reasoning": self.reasoning.value,
            "base_url": self.base_url,
            "api_key_set": bool(self.api_key),
        }


class MissingAPIKeyError(RuntimeError):
    """Raised when the selected provider has no API key configured."""


_FIELDS = ("provider", "tier", "model", "fallback_models", "temperature", "max_tokens",
           "timeout", "max_retries", "reasoning", "base_url", "api_key")


def agent_env_prefix(agent: str) -> str:
    return agent.upper().replace("-", "_").replace(" ", "_") + "_LLM_"


@lru_cache(maxsize=1)
def _load_dotenv_values() -> dict[str, str]:
    env_file = find_env_file()
    if not env_file:
        return {}
    values: dict[str, str] = {}
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.removeprefix("export ").partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def env(name: str, default: str | None = None) -> str | None:
    """Read a variable from the process environment first, then from the ``.env`` file."""
    return os.environ.get(name) or _load_dotenv_values().get(name) or default


def _agent_overrides(agent: str | None) -> dict[str, Any]:
    if not agent:
        return {}
    prefix = agent_env_prefix(agent)
    found = {}
    for name in _FIELDS:
        value = env(prefix + name.upper())
        if value not in (None, ""):
            found[name] = value
    return found


def get_llm_config(
    agent: str | None = None,
    *,
    default_tier: Tier | str | None = None,
    **overrides: Any,
) -> LLMConfig:
    """Resolve the LLM configuration for ``agent``.

    ``default_tier`` is the agent author's preferred tier; it is used only when neither
    ``LLM_TIER`` nor ``<AGENT>_LLM_TIER`` is set.
    """
    dotenv = _load_dotenv_values()
    # pydantic-settings reads os.environ; merge in .env values that are not already exported.
    merged_env = {k: v for k, v in dotenv.items() if k.startswith("LLM_") and k not in os.environ}
    base = LLMSettings(**{k.removeprefix("LLM_").lower(): v for k, v in merged_env.items()})
    data: dict[str, Any] = base.model_dump()
    if default_tier and not env("LLM_TIER"):
        data["tier"] = Tier(default_tier)
    agent_values = _agent_overrides(agent)
    data.update(agent_values)
    data.update({k: v for k, v in overrides.items() if v is not None})
    settings = LLMSettings.model_validate(
        {k: (v.get_secret_value() if isinstance(v, SecretStr) else v) for k, v in data.items()}
    )

    spec = CATALOG[settings.provider]
    provider_changed = "provider" in agent_values or "provider" in overrides
    model = settings.model
    if provider_changed and "model" not in agent_values and "model" not in overrides:
        model = None  # a global LLM_MODEL belongs to the global provider
    model = model or spec.models[settings.tier]

    if settings.fallback_models is not None:
        fallbacks = tuple(settings.fallback_models)
    else:
        fallbacks = tuple(m for m in spec.fallbacks if m != model)

    api_key = settings.api_key.get_secret_value() if settings.api_key else None
    if not api_key:
        api_key = next((v for n in spec.api_key_envs if (v := env(n))), None)

    return LLMConfig(
        provider=settings.provider,
        model=model,
        tier=settings.tier,
        api_key=api_key,
        base_url=settings.base_url or spec.openai_base_url,
        fallback_models=fallbacks,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        timeout=settings.timeout,
        max_retries=settings.max_retries,
        reasoning=settings.reasoning,
        agent=agent,
    )


def export_provider_env(config: LLMConfig) -> None:
    """Export the key under the names SDKs read implicitly (e.g. ADK reads GOOGLE_API_KEY)."""
    if not config.api_key:
        return
    for name in config.spec.api_key_envs:
        os.environ.setdefault(name, config.api_key)
