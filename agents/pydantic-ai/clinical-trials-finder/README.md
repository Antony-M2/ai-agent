# 26. Clinical Trials Finder

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/clinical-trials-finder.md](../../../docs/agents/clinical-trials-finder.md)

Finds recruiting clinical trials for a condition and location and explains them in plain language.

```bash
cd agents/pydantic-ai/clinical-trials-finder
uv sync
uv run clinical-trials-finder run "type 2 diabetes in India"
uv run clinical-trials-finder config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
