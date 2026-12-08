# 14. Market Research Crew

> **Stack:** CrewAI · **Default tier:** `fast` · **Full documentation:** [docs/agents/market-research-crew.md](../../../docs/agents/market-research-crew.md)

Researcher, analyst and writer agents produce a market report using World Bank data, Wikipedia and HN.

```bash
cd agents/crewai/market-research-crew
uv sync
uv run market-research-crew run "Electric vehicles in India"
uv run market-research-crew config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
