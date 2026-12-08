# 15. SEO Content Writer Crew

> **Stack:** CrewAI · **Default tier:** `fast` · **Full documentation:** [docs/agents/content-writer-crew.md](../../../docs/agents/content-writer-crew.md)

Topic researcher, outline strategist and writer create an SEO blog post grounded in sources.

```bash
cd agents/crewai/content-writer-crew
uv sync
uv run content-writer-crew run "Getting started with vector databases"
uv run content-writer-crew config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
