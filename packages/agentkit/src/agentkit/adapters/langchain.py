"""LangChain / LangGraph adapter (``langchain`` + provider integration packages)."""

from __future__ import annotations

from typing import Any

from agentkit.adapters.common import gemini_thinking_budget, openai_reasoning_effort, sampling_kwargs
from agentkit.config import LLMConfig, Provider

_LC_PROVIDER = {
    Provider.GEMINI: "google_genai",
    Provider.OPENAI: "openai",
    Provider.ANTHROPIC: "anthropic",
    Provider.GROQ: "groq",
    Provider.XAI: "xai",
}


def chat_model(config: LLMConfig, model: str | None = None) -> Any:
    """Return a ``BaseChatModel`` for ``config`` (or for ``model`` with the same settings)."""
    from langchain.chat_models import init_chat_model

    kwargs: dict[str, Any] = {
        "model": model or config.model,
        "model_provider": _LC_PROVIDER[config.provider],
        "api_key": config.require_key(),
        "timeout": config.timeout,
        "max_retries": config.max_retries,
        **sampling_kwargs(config),
    }
    if config.provider is Provider.GEMINI:
        budget = gemini_thinking_budget(config)
        if budget is not None:
            kwargs["thinking_budget"] = budget
    elif (effort := openai_reasoning_effort(config)) and config.provider in (Provider.OPENAI, Provider.GROQ):
        kwargs["reasoning_effort"] = effort
    if config.provider is Provider.XAI:
        kwargs.pop("timeout")
    return init_chat_model(**kwargs)


def fallback_chat_models(config: LLMConfig) -> list[Any]:
    return [chat_model(config, m) for m in config.fallback_models]


def chat_model_with_tools(config: LLMConfig, tools: list[Any], **bind_kwargs: Any) -> Any:
    """``model.bind_tools(tools)`` with the configured fallback models chained behind it."""
    primary = chat_model(config).bind_tools(tools, **bind_kwargs)
    fallbacks = [m.bind_tools(tools, **bind_kwargs) for m in fallback_chat_models(config)]
    return primary.with_fallbacks(fallbacks) if fallbacks else primary


def chat_model_resilient(config: LLMConfig) -> Any:
    """Plain chat model with fallbacks (for chains / structured output)."""
    primary = chat_model(config)
    fallbacks = fallback_chat_models(config)
    return primary.with_fallbacks(fallbacks) if fallbacks else primary


def agent_middleware(config: LLMConfig) -> list[Any]:
    """Middleware for ``langchain.agents.create_agent``: model fallback chain."""
    from langchain.agents.middleware import ModelFallbackMiddleware

    fallbacks = fallback_chat_models(config)
    return [ModelFallbackMiddleware(*fallbacks)] if fallbacks else []


def embeddings(config: LLMConfig) -> Any:
    """Embedding model. Uses ``EMBEDDINGS_PROVIDER`` (gemini|openai) or the LLM provider when it has one;
    Anthropic, Groq and xAI have no embeddings API, so those fall back to Gemini."""
    from agentkit.config import env, get_llm_config

    choice = env("EMBEDDINGS_PROVIDER") or (config.provider.value if config.provider in (Provider.GEMINI, Provider.OPENAI) else "gemini")
    if choice == "openai":
        from langchain_openai import OpenAIEmbeddings

        key = config.api_key if config.provider is Provider.OPENAI else get_llm_config(provider="openai").require_key()
        return OpenAIEmbeddings(model=env("EMBEDDINGS_MODEL", "text-embedding-3-small"), api_key=key)
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    key = config.api_key if config.provider is Provider.GEMINI else get_llm_config(provider="gemini").require_key()
    return GoogleGenerativeAIEmbeddings(model=env("EMBEDDINGS_MODEL", "gemini-embedding-2"), api_key=key)


def structured_model(config: LLMConfig, schema: Any, **kwargs: Any) -> Any:
    """``with_structured_output(schema)`` on the primary model, with the fallback chain behind it."""
    primary = chat_model(config).with_structured_output(schema, **kwargs)
    fallbacks = [m.with_structured_output(schema, **kwargs) for m in fallback_chat_models(config)]
    return primary.with_fallbacks(fallbacks) if fallbacks else primary


def text(content: Any) -> str:
    """Normalise message content (str or a list of content blocks) to plain text."""
    if hasattr(content, "content"):
        content = content.content
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
