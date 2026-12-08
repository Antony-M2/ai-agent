# 25. Drug Information Assistant

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/drug-info.md](../../../docs/agents/drug-info.md)

Summarises FDA label sections and reported adverse reactions for a medicine, with safety disclaimer.

```bash
cd agents/pydantic-ai/drug-info
uv sync
uv run drug-info run "metformin"
uv run drug-info config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
