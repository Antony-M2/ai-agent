# AI Agent Hub: 50 working AI agents across 12 frameworks

[![CI](https://github.com/Antony-M2/ai-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/Antony-M2/ai-agent/actions/workflows/ci.yml)

Fifty real, runnable AI agents, each in its own folder and uv project, built with the frameworks that Upwork clients
ask for most. Every agent calls **real public APIs** (Wikipedia, arXiv, Open-Meteo, ECB rates, CoinGecko,
GitHub, PyPI, OSV, openFDA, ClinicalTrials.gov, World Bank, Hacker News and more) and runs on **any LLM provider**
through one shared driver, [`agentkit`](docs/agentkit.md).

- **One driver, five providers.** Gemini, OpenAI, Anthropic, Groq and xAI (Grok), chosen with `LLM_PROVIDER`.
  Four model tiers, reasoning levels, fallback chains, and per-agent overrides.
- **Fully pinned and reproducible.** The latest stable Python (3.14; CrewAI needs 3.13), [uv](https://docs.astral.sh/uv/)
  for Python versions, virtual environments and lock files, exact versions in every `pyproject.toml` and `uv.lock`.
- **Opens in a dev container.** VS Code reopens the repository in a container; closing the window stops it
  (see [docs/devcontainer.md](docs/devcontainer.md)).
- **Tested.** Offline unit tests for all 50 agents, live tests for every tool, and an end-to-end LLM run per agent.

## Why agents? Upwork demand (December 2026)

Job titles on Upwork, sampled live through the Upwork connector (details and caveats in
[docs/upwork-research.md](docs/upwork-research.md)):

| Jobs with these words in the title | Postings found | Days covered | ≈ per day | vs. agents |
|---|---|---|---|---|
| "AI agent" (incl. "agentic") | 500+ | ~48 | **10+** (≈14 in the last 18 days) | 1× |
| "RAG" | ~80–120 | ~52 | ~1.8 | ≈ 1/6 |
| "MCP" | ~31–45 | ~52 | ~0.7 | ≈ 1/15 |
| "fine-tuning" | ~5–9 | ~52 | ~0.15 | ≈ 1/60 |

Agent work gets roughly 5–6× more postings than RAG, about 15× more than MCP and about 60× more than
fine-tuning, and it is rising. Upwork's own [In-Demand Skills 2026](https://upwork.com/research/in-demand-skills-2026)
report puts AI-skill demand up 109% year over year.

## Quick start

**In the dev container (recommended).** Open the folder in VS Code and choose **Reopen in Container**. The
container installs Python and uv and syncs every agent's environment.

**Locally.** Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then:

```bash
cp .env.example .env              # add at least one key, e.g. GEMINI_API_KEY (free at aistudio.google.com)
uv sync                           # hub CLI
uv run hub list                   # the 50 agents
uv run hub sync                   # create every agent's .venv from its uv.lock (or: uv run hub sync sql-analyst)
uv run hub run sql-analyst "Which product category grew fastest in 2025?"
uv run hub test                   # offline tests for all agents   (--llm for live end-to-end runs)
uv run hub docs                   # regenerate docs/ and this README from catalog.toml
```

Inside one agent:

```bash
cd agents/langgraph/research-assistant
uv sync
uv run research-assistant run "What are the main approaches to evaluating LLM agents?"
```

## Choosing the LLM

All agents read the same variables, in this order of precedence: code arguments, then per-agent
`<AGENT>_LLM_*`, then global `LLM_*`, then the defaults below. See [docs/agentkit.md](docs/agentkit.md).

| Variable | Values | Default |
|---|---|---|
| `LLM_PROVIDER` | `gemini`, `openai`, `anthropic`, `groq`, `xai` | `gemini` |
| `LLM_TIER` | `lite`, `fast`, `balanced`, `reasoning` | each agent's tier |
| `LLM_MODEL` | any model id of the provider | from the tier |
| `LLM_FALLBACK_MODELS` | comma-separated model ids | provider default chain |
| `LLM_REASONING` | `default`, `none`, `low`, `medium`, `high` | `default` |
| `LLM_TEMPERATURE` / `LLM_MAX_TOKENS` | number | provider default / 4096 |
| `<AGENT>_LLM_*` | the same, for one agent, e.g. `SQL_ANALYST_LLM_TIER=reasoning` | — |

Models per provider and tier:

| Provider | `lite` | `fast` | `balanced` | `reasoning` | Default fallbacks | API key |
|---|---|---|---|---|---|---|
| gemini | `gemini-3.5-flash-lite` | `gemini-3.5-flash` | `gemini-3.6-flash` | `gemini-pro-latest` | gemini-3.5-flash-lite, gemini-flash-lite-latest, gemini-3.1-flash-lite, gemma-4-31b-it | `GEMINI_API_KEY / GOOGLE_API_KEY` |
| openai | `gpt-5.4-nano` | `gpt-5.4-mini` | `gpt-5.5` | `gpt-5.6` | gpt-5.4-mini | `OPENAI_API_KEY` |
| anthropic | `claude-haiku-5-5` | `claude-sonnet-5-5` | `claude-opus-5-5` | `claude-opus-5-5` | claude-sonnet-5-5 | `ANTHROPIC_API_KEY` |
| groq | `qwen/qwen3.8-27b` | `openai/gpt-oss-120b` | `openai/gpt-oss-120b` | `openai/gpt-oss-120b` | qwen/qwen3.8-27b | `GROQ_API_KEY` |
| xai | `grok-4.20-non-reasoning` | `grok-4.3` | `grok-4.5` | `grok-4.7` | grok-4.20-non-reasoning | `XAI_API_KEY` |

Check a setup with `cd packages/agentkit && uv run agentkit doctor`, which sends a test prompt to every tier.

## The 50 agents

Each name links to its documentation page. ✅ means it was run end to end against the real APIs, with a live LLM wherever it uses one (see the page's *Verification* section).

| # | Agent | Framework | Pattern | Real-world data | Live test |
|---|---|---|---|---|---|
| 1 | [Research Assistant](docs/agents/research-assistant.md) | LangGraph | Plan -> parallel research (Send API) -> synthesize, explicit StateGraph | Wikipedia, arXiv | ✅ |
| 2 | [SQL Data Analyst](docs/agents/sql-analyst.md) | LangGraph | Schema inspection -> generate SQL -> execute -> repair loop on error -> answer | SQLite (local sample DB, generated on first run) | ✅ |
| 3 | [Customer Support Agent](docs/agents/customer-support.md) | LangGraph | Router node + tool-calling node + interrupt() for refund approval + SQLite checkpointer | SQLite orders DB, Local policy knowledge base | ✅ |
| 4 | [GitHub PR Reviewer](docs/agents/pr-reviewer.md) | LangGraph | Fetch PR -> per-file review (map) -> aggregate verdict (reduce) with structured output | GitHub REST API | ✅ |
| 5 | [Travel Planner](docs/agents/travel-planner.md) | LangGraph | ReAct agent (create_agent) with typed tools + fallback middleware | Open-Meteo, Nager.Date, mledoze/countries dataset, Frankfurter (ECB rates) | ✅ |
| 6 | [Deep Research (Supervisor Multi-Agent)](docs/agents/deep-research-supervisor.md) | LangGraph | Supervisor graph with sub-agents exposed as tools (agents-as-tools) | Wikipedia, arXiv, OpenAlex, Hacker News | ✅ |
| 7 | [Inbox Triage & Reply Drafter](docs/agents/email-triage.md) | LangGraph | Batch graph: classify (structured output) -> conditional draft -> persist | Local .eml mailbox (sample included), Optional SMTP/IMAP | ✅ |
| 8 | [B2B Lead Qualifier](docs/agents/lead-qualifier.md) | LangGraph | Research tools -> structured scoring (Pydantic schema) -> outreach draft | Wikipedia, GitHub, Hacker News | ✅ |
| 9 | [Adaptive RAG over Docs](docs/agents/adaptive-rag.md) | LangGraph | Retrieve -> grade -> (rewrite -> retrieve) -> generate, in-memory vector store | Gemini embeddings (or OpenAI), Local markdown docs | ✅ |
| 10 | [Long-Term Memory Assistant](docs/agents/memory-companion.md) | LangGraph | Memory extraction node + store namespace per user + checkpointer per thread | SQLite (checkpoints), LangGraph store | ✅ |
| 11 | [Tech News Digest](docs/agents/news-digest.md) | LangChain | create_agent with tools + summarization | Hacker News (Algolia) | ✅ |
| 12 | [English Vocabulary Tutor](docs/agents/language-tutor.md) | LangChain | create_agent + tool + system prompt persona | Free Dictionary API | ✅ |
| 13 | [Structured Web Extractor](docs/agents/web-extractor.md) | LangChain | Fetch -> with_structured_output(Pydantic) | Any public web page (HTTP) | ✅ |
| 14 | [Market Research Crew](docs/agents/market-research-crew.md) | CrewAI | Sequential crew: researcher -> analyst -> writer | World Bank, Wikipedia, Hacker News | ✅ |
| 15 | [SEO Content Writer Crew](docs/agents/content-writer-crew.md) | CrewAI | Sequential crew with task context passing | Wikipedia, Stack Overflow | ✅ |
| 16 | [Job Hunter Crew](docs/agents/job-hunter-crew.md) | CrewAI | Sequential crew: sourcer -> matcher -> coach | Hacker News 'Who is hiring?' (Algolia), Remotive jobs API | ✅ |
| 17 | [Crypto & FX Investment Research Crew](docs/agents/investment-research-crew.md) | CrewAI | Hierarchical-free sequential crew with structured final output | CoinGecko, Frankfurter (ECB), World Bank | ✅ |
| 18 | [Technical Recruiter Crew](docs/agents/recruiter-crew.md) | CrewAI | Sequential crew with tools + Pydantic task output | GitHub REST API | ✅ |
| 19 | [Travel Concierge (Handoffs)](docs/agents/travel-concierge-handoffs.md) | OpenAI Agents SDK | Handoffs between agents | Open-Meteo, Frankfurter, Nager.Date | ✅ |
| 20 | [Crypto Market Analyst (Guardrails)](docs/agents/crypto-analyst.md) | OpenAI Agents SDK | Agent + function tools + input guardrail | CoinGecko | ✅ |
| 21 | [Dependency Security Auditor](docs/agents/dependency-security-auditor.md) | OpenAI Agents SDK | Agent + tools + structured output_type | OSV.dev, PyPI JSON API | ✅ |
| 22 | [Book Recommender](docs/agents/book-recommender.md) | OpenAI Agents SDK | Single agent + tools + session memory (SQLiteSession) | Open Library | ✅ |
| 23 | [Earthquake Monitor](docs/agents/earthquake-monitor.md) | OpenAI Agents SDK | Agent + tools (geocode -> radius search) | USGS Earthquake API, Open-Meteo geocoding | ✅ |
| 24 | [Academic Paper Finder](docs/agents/paper-finder.md) | Pydantic AI | Agent with typed output_type (list of Paper models) | OpenAlex, arXiv, Crossref | ✅ |
| 25 | [Drug Information Assistant](docs/agents/drug-info.md) | Pydantic AI | Agent + tools + typed DrugSummary output | openFDA | ✅ |
| 26 | [Clinical Trials Finder](docs/agents/clinical-trials-finder.md) | Pydantic AI | Agent + deps (dependency injection) + typed output | ClinicalTrials.gov v2 | ✅ |
| 27 | [Country Economic Briefing](docs/agents/country-analyst.md) | Pydantic AI | Agent + parallel tool calls + typed output | mledoze/countries dataset, World Bank, Open-Meteo geocoding | ✅ |
| 28 | [Invoice Data Extractor](docs/agents/invoice-extractor.md) | Pydantic AI | Structured extraction with output validator + retry | Local PDF/text files (sample generated) | ✅ |
| 29 | [Dependency Upgrade Advisor](docs/agents/dependency-upgrade-advisor.md) | Pydantic AI | Agent + tools + typed UpgradePlan | PyPI, GitHub releases | ✅ |
| 30 | [Stack Overflow Debugging Helper](docs/agents/stackoverflow-helper.md) | Pydantic AI | Agent + tools + streamed text output | Stack Exchange API | ✅ |
| 31 | [Docs RAG Q&A](docs/agents/docs-rag.md) | LlamaIndex | VectorStoreIndex + query engine with source nodes, persistent storage | Gemini embeddings (or OpenAI), Local docs/ | ✅ |
| 32 | [PDF Question Answering](docs/agents/pdf-qa.md) | LlamaIndex | PDF reader -> SentenceSplitter -> VectorStoreIndex -> citation query engine | Local PDFs (sample generated), Gemini embeddings | ✅ |
| 33 | [Hybrid Search RAG (BM25 + Vectors)](docs/agents/hybrid-search-rag.md) | LlamaIndex | Custom BM25 retriever + vector retriever + QueryFusionRetriever | Wikipedia, Gemini embeddings | ✅ |
| 34 | [FX & Macro Function Agent](docs/agents/finance-function-agent.md) | LlamaIndex | FunctionAgent (AgentWorkflow) with FunctionTools | Frankfurter (ECB), World Bank | ✅ |
| 35 | [CSV Data Analyst (Code Agent)](docs/agents/data-analyst-code-agent.md) | smolagents (Hugging Face) | CodeAgent with authorized imports (pandas, numpy) | Local CSV (sample generated) | ✅ |
| 36 | [Wikipedia Fact Finder](docs/agents/wiki-trivia.md) | smolagents (Hugging Face) | ToolCallingAgent with @tool functions | Wikipedia | ✅ |
| 37 | [GitHub Repository Analyst](docs/agents/github-repo-analyst.md) | smolagents (Hugging Face) | ToolCallingAgent + planning interval | GitHub REST API | ✅ |
| 38 | [Math Problem Solver](docs/agents/math-solver.md) | smolagents (Hugging Face) | CodeAgent with sympy authorized | Local Python sandbox | ✅ |
| 39 | [Personal Finance Assistant](docs/agents/finance-agent.md) | Agno | Agno Agent + SqliteDb history + fallback models | Frankfurter, CoinGecko | ✅ |
| 40 | [Research Team (Agno Team)](docs/agents/research-team.md) | Agno | agno.team.Team (coordinate mode) | Wikipedia, arXiv, Hacker News | ✅ |
| 41 | [Weather Briefing with Memory](docs/agents/weather-briefing.md) | Agno | Agent + agentic memory + session storage (SQLite) | Open-Meteo | ✅ |
| 42 | [Fact Checker](docs/agents/fact-checker.md) | Agno | Agent with output_schema (structured verdict) | Wikipedia | ✅ |
| 43 | [ADK Weather & Time Agent](docs/agents/adk-weather-time.md) | Google ADK | LlmAgent + function tools + InMemoryRunner | Open-Meteo | ✅ |
| 44 | [ADK Multi-Agent Trip Coordinator](docs/agents/adk-trip-coordinator.md) | Google ADK | LlmAgent with sub_agents (agent transfer) | Wikipedia, Open-Meteo, Nager.Date, Frankfurter | ✅ |
| 45 | [ADK Content Pipeline](docs/agents/adk-content-pipeline.md) | Google ADK | SequentialAgent + output_key state passing | Wikipedia | ✅ |
| 46 | [IT Helpdesk Agent](docs/agents/it-helpdesk.md) | Microsoft Agent Framework | Agent + tools + AgentSession (multi-turn) | SQLite tickets DB, Stack Exchange API | ✅ |
| 47 | [Meeting Scheduler](docs/agents/meeting-scheduler.md) | Microsoft Agent Framework | Agent + tools operating on a local .ics calendar | Local .ics calendar, Nager.Date, World time (zoneinfo) | ✅ |
| 48 | [MCP Real-World Tools Server](docs/agents/mcp-tools-server.md) | MCP (FastMCP) | FastMCP server (tools + resource + prompt) | Open-Meteo, Wikipedia, Frankfurter, arXiv, OSV | ✅ |
| 49 | [MCP Client Agent](docs/agents/mcp-client-agent.md) | MCP (FastMCP) | Agent + MCPServerStdio toolset | mcp-tools-server (stdio) | ✅ |
| 50 | [DSPy ReAct Research Q&A](docs/agents/dspy-research-qa.md) | DSPy | dspy.ReAct + Signature + Evaluate | Wikipedia | ✅ |

## Frameworks

| Framework | Agents | Python | Pinned packages |
|---|---|---|---|
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | 10 | 3.14 | `langgraph==1.2.25`, `langchain==1.5.2` … |
| [LangChain](https://docs.langchain.com/oss/python/langchain/overview) | 3 | 3.14 | `langchain==1.5.2`, `langchain-core==1.9.2` … |
| [CrewAI](https://docs.crewai.com) | 5 | 3.13 | `crewai[google-genai,anthropic,litellm]==1.15.50` |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | 5 | 3.14 | `openai-agents==0.26.2`, `openai==3.66.0` |
| [Pydantic AI](https://ai.pydantic.dev) | 7 | 3.14 | `pydantic-ai-slim[google,openai,anthropic,groq]==2.79.0` |
| [LlamaIndex](https://developers.llamaindex.ai/python/framework/) | 4 | 3.14 | `llama-index-core==0.14.26`, `llama-index-llms-google-genai==0.12.1` … |
| [smolagents (Hugging Face)](https://huggingface.co/docs/smolagents) | 4 | 3.14 | `smolagents[litellm]==1.26.0` |
| [Agno](https://docs.agno.com) | 4 | 3.14 | `agno==3.3.1`, `google-genai==3.8.0` … |
| [Google ADK](https://google.github.io/adk-docs/) | 3 | 3.14 | `google-adk==2.16.0`, `litellm==1.112.3` |
| [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/) | 2 | 3.14 | `agent-framework-core==1.26.0`, `agent-framework-openai==1.18.2` |
| [MCP (FastMCP)](https://gofastmcp.com) | 2 | 3.14 | `fastmcp==4.2.5`, `pydantic-ai-slim[google,openai,anthropic,groq,mcp]==2.79.0` |
| [DSPy](https://dspy.ai) | 1 | 3.14 | `dspy[litellm]==3.5.0` |

## Repository layout

```text
.devcontainer/          dev container (Python 3.14 + uv), stops when VS Code closes
.vscode/                debug configurations (generated), editor settings, recommended extensions
.github/workflows/      CI: lint, driver and tool tests, every agent's offline tests, dev container build
agents/<framework>/<agent>/
    pyproject.toml      pinned dependencies + `<agent>` command      uv.lock   exact versions
    src/<package>/      agent.py (the agent), main.py (CLI), sample data generators
    tests/              offline tests + `-m llm` end-to-end test
packages/agentkit/      shared LLM driver, framework adapters and real-world tools
hub/                    `hub` CLI: list, scaffold, sync, lock, test, run, docs
catalog.toml            the source of truth for agents, frameworks and pinned versions
docs/                   one page per agent + guides (generated by `uv run hub docs`)
```

## Documentation

- [All agents](docs/index.md): the index, grouped by framework
- [Architecture](docs/architecture.md): how the driver, adapters, tools and agents fit together
- [agentkit LLM driver](docs/agentkit.md): providers, tiers, reasoning, fallbacks, per-agent overrides
- [Tools reference](docs/tools.md): every real-world tool and the API behind it
- [Dev container](docs/devcontainer.md): the container setup and lifecycle
- [Testing](docs/testing.md): offline, live-API and end-to-end tests
- [Debugging](docs/debugging.md): VS Code debug configurations for any agent, agentkit and the MCP server
- [Upwork demand research](docs/upwork-research.md): the job-market data behind the selection

## Notes

- **Free Gemini keys** allow about 20 requests per model per day. Agents fall back through several Gemini
  models automatically, but multi-agent crews make many calls; use a paid key for heavy use.
- **Health and finance agents** give information, not advice; they say so in their output.
- **Keys** live only in `.env`, which git ignores. Never commit it.

<!-- Generated by `uv run hub docs` from catalog.toml and the source code. Do not edit by hand. -->
