"""LlamaIndex adapter."""

from __future__ import annotations

import functools
import itertools
import logging
from typing import Any

from agentkit.config import LLMConfig, Provider

log = logging.getLogger(__name__)


def llm(config: LLMConfig) -> Any:
    """LLM for ``config``; wrapped in a fallback LLM when ``config.fallback_models`` is set."""
    primary = _llm(config, config.model)
    if not config.fallback_models:
        return primary
    return _fallback_class()(llms=[primary, *(_llm(config, m) for m in config.fallback_models)])


def _llm(config: LLMConfig, model: str) -> Any:
    key = config.require_key()
    common: dict[str, Any] = {"max_retries": config.max_retries}
    if config.temperature is not None:
        common["temperature"] = config.temperature
    if config.max_tokens is not None:
        common["max_tokens"] = config.max_tokens
    match config.provider:
        case Provider.GEMINI:
            from llama_index.llms.google_genai import GoogleGenAI

            # Explicit context_window / max_tokens skip a models.get() network call per instance.
            common.setdefault("max_tokens", 8192)
            return GoogleGenAI(model=model, api_key=key, context_window=1_048_576, **common)
        case Provider.OPENAI:
            from llama_index.llms.openai import OpenAI

            return OpenAI(model=model, api_key=key, timeout=config.timeout, **common)
        case Provider.ANTHROPIC:
            from llama_index.llms.anthropic import Anthropic

            return Anthropic(model=model, api_key=key, timeout=config.timeout, **common)
        case Provider.GROQ | Provider.XAI:
            from llama_index.llms.openai_like import OpenAILike

            return OpenAILike(
                model=model, api_base=config.base_url, api_key=key, timeout=config.timeout,
                is_chat_model=True, is_function_calling_model=True, context_window=128_000, **common,
            )
    raise ValueError(config.provider)


@functools.cache
def _fallback_class() -> type:
    from llama_index.core.llms.function_calling import FunctionCallingLLM

    class FallbackLLM(FunctionCallingLLM):
        """Delegates to the first LLM that answers; moves on when a call (or a stream's first chunk) fails.

        All LLMs come from one provider, so prepared tool kwargs are valid for every one of them.
        """

        llms: list[Any]

        @classmethod
        def class_name(cls) -> str:
            return "FallbackLLM"

        @property
        def metadata(self) -> Any:
            return self.llms[0].metadata

        def _prepare_chat_with_tools(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
            return self.llms[0]._prepare_chat_with_tools(*args, **kwargs)

        def get_tool_calls_from_response(self, *args: Any, **kwargs: Any) -> Any:
            return self.llms[0].get_tool_calls_from_response(*args, **kwargs)

        def _call(self, method: str, *args: Any, **kwargs: Any) -> Any:
            for i, candidate in enumerate(self.llms):
                try:
                    return getattr(candidate, method)(*args, **kwargs)
                except Exception as exc:
                    if i == len(self.llms) - 1:
                        raise
                    log.warning("%s failed (%.120s); falling back to %s", candidate.model, exc, self.llms[i + 1].model)
            raise AssertionError

        async def _acall(self, method: str, *args: Any, **kwargs: Any) -> Any:
            for i, candidate in enumerate(self.llms):
                try:
                    return await getattr(candidate, method)(*args, **kwargs)
                except Exception as exc:
                    if i == len(self.llms) - 1:
                        raise
                    log.warning("%s failed (%.120s); falling back to %s", candidate.model, exc, self.llms[i + 1].model)
            raise AssertionError

        def _stream(self, method: str, *args: Any, **kwargs: Any) -> Any:
            for i, candidate in enumerate(self.llms):
                try:
                    gen = getattr(candidate, method)(*args, **kwargs)
                    first = next(gen)
                except StopIteration:
                    return iter(())
                except Exception as exc:
                    if i == len(self.llms) - 1:
                        raise
                    log.warning("%s failed (%.120s); falling back", candidate.model, exc)
                    continue
                return itertools.chain([first], gen)
            raise AssertionError

        async def _astream(self, method: str, *args: Any, **kwargs: Any) -> Any:
            for i, candidate in enumerate(self.llms):
                try:
                    gen = await getattr(candidate, method)(*args, **kwargs)
                    first = await anext(gen)
                except StopAsyncIteration:
                    first, gen = None, None
                except Exception as exc:
                    if i == len(self.llms) - 1:
                        raise
                    log.warning("%s failed (%.120s); falling back", candidate.model, exc)
                    continue

                async def chained(first: Any = first, gen: Any = gen) -> Any:
                    if gen is None:
                        return
                    yield first
                    async for item in gen:
                        yield item

                return chained()
            raise AssertionError

        def chat(self, messages: Any, **kwargs: Any) -> Any:
            return self._call("chat", messages, **kwargs)

        def complete(self, prompt: str, formatted: bool = False, **kwargs: Any) -> Any:
            return self._call("complete", prompt, formatted=formatted, **kwargs)

        def stream_chat(self, messages: Any, **kwargs: Any) -> Any:
            return self._stream("stream_chat", messages, **kwargs)

        def stream_complete(self, prompt: str, formatted: bool = False, **kwargs: Any) -> Any:
            return self._stream("stream_complete", prompt, formatted=formatted, **kwargs)

        async def achat(self, messages: Any, **kwargs: Any) -> Any:
            return await self._acall("achat", messages, **kwargs)

        async def acomplete(self, prompt: str, formatted: bool = False, **kwargs: Any) -> Any:
            return await self._acall("acomplete", prompt, formatted=formatted, **kwargs)

        async def astream_chat(self, messages: Any, **kwargs: Any) -> Any:
            return await self._astream("astream_chat", messages, **kwargs)

        async def astream_complete(self, prompt: str, formatted: bool = False, **kwargs: Any) -> Any:
            return await self._astream("astream_complete", prompt, formatted=formatted, **kwargs)

    return FallbackLLM


def embed_model(config: LLMConfig) -> Any:
    """Embedding model. Uses ``EMBEDDINGS_PROVIDER`` (gemini|openai) or the LLM provider when it has one;
    Anthropic, Groq and xAI have no embeddings API, so those fall back to Gemini."""
    from agentkit.config import env, get_llm_config

    choice = env("EMBEDDINGS_PROVIDER") or (config.provider.value if config.provider in (Provider.GEMINI, Provider.OPENAI) else "gemini")
    if choice == "openai":
        from llama_index.embeddings.openai import OpenAIEmbedding

        openai = config if config.provider is Provider.OPENAI else get_llm_config(provider="openai")
        return OpenAIEmbedding(model=env("EMBEDDINGS_MODEL", "text-embedding-3-small"), api_key=openai.require_key())
    from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

    gemini = config if config.provider is Provider.GEMINI else get_llm_config(provider="gemini")
    return _rate_limited_gemini_embedding(GoogleGenAIEmbedding)(
        model_name=env("EMBEDDINGS_MODEL", "gemini-embedding-2"),
        api_key=gemini.require_key(),
        embed_batch_size=50,
        retries=1,  # retries are done below, waiting as long as the API asks
    )


def _rate_limited_gemini_embedding(base: type) -> type:
    """``GoogleGenAIEmbedding`` that waits out per-minute quotas (free tier: 100 texts a minute) and fails
    fast on daily ones, instead of the package's fixed exponential backoff."""
    from agentkit.adapters.common import acall_with_rate_limit_retry, call_with_rate_limit_retry

    class RateLimitedGoogleGenAIEmbedding(base):  # type: ignore[misc, valid-type]
        @classmethod
        def class_name(cls) -> str:
            return "RateLimitedGoogleGenAIEmbedding"

        def _embed_texts(self, texts: list[str], task_type: str | None = None) -> list[list[float]]:
            return call_with_rate_limit_retry(lambda: super(RateLimitedGoogleGenAIEmbedding, self)._embed_texts(texts, task_type), what="embeddings")

        async def _aembed_texts(self, texts: list[str], task_type: str | None = None) -> list[list[float]]:
            return await acall_with_rate_limit_retry(
                lambda: super(RateLimitedGoogleGenAIEmbedding, self)._aembed_texts(texts, task_type), what="embeddings"
            )

    return RateLimitedGoogleGenAIEmbedding
