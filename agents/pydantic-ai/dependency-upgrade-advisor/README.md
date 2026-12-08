# 29. Dependency Upgrade Advisor

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/dependency-upgrade-advisor.md](../../../docs/agents/dependency-upgrade-advisor.md)

Compares pinned Python dependencies with the latest PyPI releases and release notes and plans safe upgrades.

```bash
cd agents/pydantic-ai/dependency-upgrade-advisor
uv sync
uv run dependency-upgrade-advisor run "requirements-sample.txt"
uv run dependency-upgrade-advisor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
