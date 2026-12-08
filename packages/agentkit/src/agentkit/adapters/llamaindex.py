"""LlamaIndex adapter."""

from __future__ import annotations

from typing import Any

from agentkit.config import LLMConfig, Provider


def llm(config: LLMConfig) -> Any:
    key = config.require_key()
    common: dict[str, Any] = {"max_retries": config.max_retries}
    if config.temperature is not None:
        common["temperature"] = config.temperature
    if config.max_tokens is not None:
        common["max_tokens"] = config.max_tokens
    match config.provider:
        case Provider.GEMINI:
            from llama_index.llms.google_genai import GoogleGenAI

            return GoogleGenAI(model=config.model, api_key=key, **common)
        case Provider.OPENAI:
            from llama_index.llms.openai import OpenAI

            return OpenAI(model=config.model, api_key=key, timeout=config.timeout, **common)
        case Provider.ANTHROPIC:
            from llama_index.llms.anthropic import Anthropic

            return Anthropic(model=config.model, api_key=key, timeout=config.timeout, **common)
        case Provider.GROQ | Provider.XAI:
            from llama_index.llms.openai_like import OpenAILike

            return OpenAILike(
                model=config.model, api_base=config.base_url, api_key=key, timeout=config.timeout,
                is_chat_model=True, is_function_calling_model=True, context_window=128_000, **common,
            )
    raise ValueError(config.provider)


def embed_model(config: LLMConfig) -> Any:
    if config.provider is Provider.OPENAI:
        from llama_index.embeddings.openai import OpenAIEmbedding

        return OpenAIEmbedding(model="text-embedding-3-small", api_key=config.require_key())
    from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

    from agentkit.config import get_llm_config

    gemini = config if config.provider is Provider.GEMINI else get_llm_config(provider="gemini")
    return GoogleGenAIEmbedding(model_name="gemini-embedding-2", api_key=gemini.require_key())
