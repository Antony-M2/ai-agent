# Testing

There are three levels of tests, from free and fast to live and slow.

| Level | What it checks | Needs | Command |
|---|---|---|---|
| Offline | Agents build with their framework; data generators, SQL guards, parsers, routing, validators, calendars, ticket stores, BM25 ranking, MCP protocol | nothing | `uv run hub test` |
| Live tools | Every shared tool against its real public API | internet | `cd packages/agentkit && uv run pytest -m live` |
| End to end | Each agent's example prompt against a real LLM | an API key | `uv run hub test --llm` (or `uv run pytest -m llm` in an agent) |

```bash
uv run hub test                        # all 50 agents, offline (runs 4 in parallel)
uv run hub test sql-analyst pdf-qa     # just these
uv run hub test --llm research-assistant
cd packages/agentkit && uv run pytest  # driver unit tests + live tool tests
uv run ruff check .                    # lint (also via pre-commit)
```

Offline tests set a dummy API key (`dummy_key` fixture) so models can be constructed without network access.
End-to-end tests use the provider in `.env`; with a free Gemini key run them a few at a time, because each
model allows about 20 requests a day, and the RAG agents' first run spends a few hundred embedding requests
(of 1,000 a day) to index the docs.

## Continuous integration

[`.github/workflows/ci.yml`](../.github/workflows/ci.yml) runs on every push, and on pull requests from forks:

| Job | What it does |
|---|---|
| Lint and generated files | `ruff check`, and `hub scaffold` + `hub docs` must leave no diff (docs and scaffolding match `catalog.toml`) |
| agentkit driver and live tools | The driver's unit tests and the live test of every tool against its public API |
| Agents (one job per framework) | `hub sync` from the lock files (`--locked`, so a stale lock fails) and the offline tests |
| Dev container | Builds `.devcontainer/` as committed, runs `post-create.sh` (all 50 environments), then lint and three agents' tests inside it |

CI has no LLM key, so end-to-end runs (`hub test --llm`) stay manual.

## Status

On 2026-12-08:

- all 50 agents passed their offline tests;
- all 30 live API tests of the shared tools passed (every public API used by the agents);
- every agent was run end to end on Gemini (free tier) with its example prompt, plus extra checks: the
  customer-support refund approval interrupt, memory across sessions (memory-companion, weather-briefing),
  ticket creation with troubleshooting notes (it-helpdesk), the trade guardrail (crypto-analyst), agent transfers
  (adk-trip-coordinator), and a DSPy dev-set evaluation (80%);
- the test sandbox blocked a few hosts (GitHub's user and search endpoints, REST Countries' file host), so
  recruiter-crew reported insufficient data and country-analyst used its World Bank fallback; both work
  normally with ordinary internet access;
- the dev container image was built and `post-create.sh`, `hub sync` and `hub test` were run inside it.

Each agent's documentation page has a *Verification* section with what was checked.
