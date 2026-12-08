# agentkit: the common LLM driver

Every agent in this repository gets its model from [`packages/agentkit`](../packages/agentkit). Switching
provider, model, tier or reasoning level is a matter of environment variables; no agent code changes.

```text
 .env / environment ──► get_llm_config(agent) ──► LLMConfig ──► adapters.<framework>.model(config) ──► framework
                          (precedence rules)       (frozen)       (LangChain, Pydantic AI, ADK, …)
```

## Providers and tiers

Five providers are built in. Each has four **tiers**, so an agent asks for "a fast model" rather than a specific
model id, and a fallback chain tried when the main model is rate-limited, overloaded or unavailable.

| Provider | `LLM_PROVIDER` | API key variable | How agents reach it |
|---|---|---|---|
| Google Gemini | `gemini` | `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | Native Google SDK in each framework; OpenAI-compatible endpoint for the Agents SDK and Agent Framework |
| OpenAI | `openai` | `OPENAI_API_KEY` | Native |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` | Native (OpenAI-compatible endpoint for the Agents SDK and Agent Framework) |
| Groq | `groq` | `GROQ_API_KEY` | Native or OpenAI-compatible |
| xAI (Grok) | `xai` | `XAI_API_KEY` | Native or OpenAI-compatible |

The current model per tier is printed by `uv run agentkit models` (run in `packages/agentkit`) and listed in the
[README](../README.md#choosing-the-llm). In short:

| Tier | Meant for |
|---|---|
| `lite` | Classification, grading, extraction, simple tool calls (cheapest) |
| `fast` | The default for most agents: tool use and writing |
| `balanced` | Longer reasoning, code review |
| `reasoning` | The provider's strongest reasoning model |

## Settings

| Variable | Values | Default | Notes |
|---|---|---|---|
| `LLM_PROVIDER` | `gemini` `openai` `anthropic` `groq` `xai` | `gemini` | |
| `LLM_TIER` | `lite` `fast` `balanced` `reasoning` | the agent's own tier | Setting it overrides every agent's default |
| `LLM_MODEL` | model id | from the tier | Ignored if a per-agent override changes the provider |
| `LLM_FALLBACK_MODELS` | comma-separated ids | provider chain | Empty string disables fallbacks |
| `LLM_REASONING` | `default` `none` `low` `medium` `high` | `default` | Gemini thinking budget (0 / 1k / 8k / 24k tokens) or OpenAI/Groq/xAI reasoning effort |
| `LLM_TEMPERATURE` | float | provider default | |
| `LLM_MAX_TOKENS` | int | `4096` | |
| `LLM_TIMEOUT` | seconds | `120` | |
| `LLM_MAX_RETRIES` | int | `2` | Per model, before falling back |
| `LLM_BASE_URL` | URL | provider's | Use any OpenAI-compatible server (a gateway, vLLM, Ollama, …) |
| `LLM_API_KEY` | key | provider key variable | Rarely needed |
| `EMBEDDINGS_PROVIDER` / `EMBEDDINGS_MODEL` | `gemini` / `openai`, model id | `gemini-embedding-2` | RAG agents |
| `AGENTKIT_ENV_FILE` | path | nearest `.env` upwards | |

### Per-agent overrides

Prefix any setting with the agent's slug in upper case to change it for that agent only:

```bash
SQL_ANALYST_LLM_TIER=reasoning           # this agent uses the reasoning tier
PR_REVIEWER_LLM_PROVIDER=anthropic       # and this one runs on Claude
PR_REVIEWER_LLM_MODEL=claude-opus-5-5
```

### Precedence

1. Arguments passed in code: `get_llm_config(AGENT, tier="lite")`
2. Per-agent variables: `<AGENT>_LLM_*`
3. Global variables: `LLM_*` (process environment first, then `.env`)
4. The agent's default tier (`default_tier=` in its code, the *tier* column in the catalog)
5. Built-in defaults

## Fallbacks in every framework

Most frameworks have no built-in model fallback, so agentkit adds one per framework:

| Framework | Mechanism |
|---|---|
| LangChain / LangGraph | `Runnable.with_fallbacks` and `ModelFallbackMiddleware` for `create_agent` |
| Pydantic AI | `FallbackModel` |
| OpenAI Agents SDK | `FallbackModel` implementing the SDK's `Model` interface |
| LlamaIndex | `FallbackLLM` (a `FunctionCallingLLM` wrapper, streaming included) |
| Google ADK | `FallbackLlm` (a `BaseLlm` wrapper) |
| Microsoft Agent Framework | Chat middleware that retries with `options["model"]` set to the next model |
| Agno | The framework's own `fallback_models` |
| smolagents / DSPy | LiteLLM `fallbacks` |
| CrewAI | The whole crew is retried with the next model |

A fallback triggers on rate limits (429), overload (5xx), timeouts and connection errors, never on errors
in the request itself.

> **Gemini and tools over the OpenAI-compatible endpoint.** Gemini's thinking models return a
> `thought_signature` with each tool call that must be sent back on the next turn. The Agent Framework adapter
> re-attaches these automatically (`agentkit.adapters.maf.preserve_thought_signatures`).

## Using it in code

```python
from agentkit import get_llm_config, complete
from agentkit.adapters import langchain as lc, pydantic_ai as pai

cfg = get_llm_config("my-agent", default_tier="fast")   # honours all the variables above
cfg.describe()                                         # dict for logging (no secrets)

llm = lc.chat_model_resilient(cfg)                     # LangChain chat model with fallbacks
model = pai.model(cfg)                                 # Pydantic AI model (FallbackModel if needed)
text = complete("Say hi", cfg)                         # dependency-free call (httpx, OpenAI-compatible)
```

Adapters: `langchain`, `pydantic_ai`, `openai_agents`, `llamaindex`, `litellm_based` (CrewAI, smolagents,
DSPy), `agno`, `adk`, `maf` (Microsoft Agent Framework).

## Command line

```bash
cd packages/agentkit
uv run agentkit config                       # resolved settings (add --agent sql-analyst for its overrides)
uv run agentkit models                       # provider x tier table
uv run agentkit doctor                       # send a test prompt to every tier of LLM_PROVIDER
uv run agentkit doctor --provider openai --tier fast
```

Each agent also has `uv run <agent> config`.

## Free-tier notes

A free Gemini key allows about 20 requests per model per day. The default fallback chain spreads load over
several models (each has its own quota), which is enough to try every agent. Multi-agent crews and teams make
many calls; use a paid key or another provider for regular use. Retired models (for example `gemini-2.5-*`, retired
on 2026-12-01) are not used.

Embeddings on the free tier allow 100 texts a minute and 1,000 a day per model. The RAG agents' embedding
models wait out the per-minute limit (as long as the API asks, logged as `rate limited, waiting N s`), so
indexing this repository's docs takes a few minutes the first time; the vectors are then cached under the
agent's `.data/` folder. A daily limit fails at once instead of retrying. Set
`EMBEDDINGS_MODEL=gemini-embedding-001` to use another model's quota; caches are kept per model.
