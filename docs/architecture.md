# Architecture

```text
catalog.toml ──► hub (scaffold, sync, lock, test, run, docs)
                  │
                  ▼
agents/<framework>/<agent>/            one independent uv project per agent
    pyproject.toml + uv.lock           exact framework versions (frameworks conflict, so no shared venv)
    src/<package>/agent.py             AGENT, EXAMPLE, build(), run(prompt)
    src/<package>/main.py              CLI from agentkit.runtime.make_cli
    tests/test_agent.py                offline tests + @pytest.mark.llm end-to-end test
          │ depends on (editable path dependency)
          ▼
packages/agentkit/
    config.py        get_llm_config(): provider, tier, model, fallbacks, reasoning from env / .env
    adapters/        LLMConfig ──► the framework's model object (+ fallback wrappers)
    tools/           real-world tools: plain typed functions with Google-style docstrings
    llm.py           dependency-free completion call (used by `agentkit doctor`)
    runtime.py       CLI, logging and result rendering shared by every agent
```

## Design decisions

**One uv project per agent.** CrewAI, LangChain, LlamaIndex, Google ADK and the others pin incompatible versions
of shared libraries (`openai`, `google-genai`, `pydantic`, `tenacity`, …). Each agent therefore has its own
`.venv` and `uv.lock` with exact versions, while sharing code through the editable `agentkit` path dependency.
CrewAI agents use Python 3.13 (its supported maximum); all others use 3.14.

**`catalog.toml` is the source of truth.** Frameworks, their pinned packages and every agent's metadata live
there. `uv run hub scaffold` regenerates each agent's `pyproject.toml`, `README.md`, CLI and test fixtures from it
(never `agent.py` or `test_agent.py`), and `uv run hub docs` regenerates `docs/agents/*.md`, `docs/index.md`,
`docs/tools.md` and the README.

**Tools are plain functions.** A tool such as `get_weather_for_place(place: str, days: int = 3) -> dict` has type
hints and an `Args:` docstring, which is all LangChain, Pydantic AI, OpenAI Agents, CrewAI, LlamaIndex,
smolagents, Agno, ADK, Agent Framework, DSPy and FastMCP need to build a tool schema. Tools raise `ToolError`;
`agentkit.tools.safe()` wraps a tool so the model receives `{"error": "..."}` and can recover instead of
crashing the run.

**HTTP etiquette.** All tools share one `httpx` client with a descriptive User-Agent, retries with exponential
backoff that honour `Retry-After`, and per-host minimum intervals (Wikipedia, arXiv, CoinGecko, Stack Exchange).
Every API used is free and keyless; `GITHUB_TOKEN` is optional.

**Provider independence.** Agents call `get_llm_config(AGENT, default_tier=...)` and an adapter; they never name a
provider. See [agentkit.md](agentkit.md).

## Patterns covered

| Pattern | Agents |
|---|---|
| Graph workflows with map-reduce (`Send`), routing and repair loops | research-assistant, sql-analyst, pr-reviewer, email-triage |
| Human-in-the-loop (`interrupt` + checkpoints) | customer-support |
| Long-term memory | memory-companion (LangGraph store), weather-briefing (Agno memories), book-recommender (Agents SDK sessions) |
| Supervisor / multi-agent | deep-research-supervisor, research-team (Agno Team), adk-trip-coordinator (agent transfer), travel-concierge-handoffs (handoffs), five CrewAI crews |
| Sequential pipelines | adk-content-pipeline, CrewAI crews |
| Guardrails | crypto-analyst (input guardrail) |
| Structured output and validation | invoice-extractor (output validator + retry), dependency-security-auditor, fact-checker, recruiter-crew |
| RAG | adaptive-rag (corrective / self-grading), docs-rag (persistent index), pdf-qa (citations), hybrid-search-rag (BM25 + vectors) |
| Code-writing agents | data-analyst-code-agent, math-solver (smolagents CodeAgent) |
| MCP | mcp-tools-server (FastMCP server), mcp-client-agent (client over stdio) |
| Declarative / optimisable programs | dspy-research-qa |

## Data the agents create

Runtime data goes to each agent's `.data/` folder (git-ignored): SQLite databases (orders, tickets, checkpoints,
memories, sessions), generated sample files (invoice PDF, handbook PDF, orders CSV, `.ics` calendar) and indexes.
Delete the folder to reset an agent.
