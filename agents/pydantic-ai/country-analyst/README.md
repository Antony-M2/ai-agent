# 27. Country Economic Briefing

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/country-analyst.md](../../../docs/agents/country-analyst.md)

Combines REST Countries facts with World Bank indicators into a typed economic briefing.

```bash
cd agents/pydantic-ai/country-analyst
uv sync
uv run country-analyst run "Vietnam"
uv run country-analyst config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
