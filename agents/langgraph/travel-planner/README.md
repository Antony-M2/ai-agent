# 5. Travel Planner

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/travel-planner.md](../../../docs/agents/travel-planner.md)

Builds a day-by-day itinerary using live weather, public holidays, country facts and currency rates.

```bash
cd agents/langgraph/travel-planner
uv sync
uv run travel-planner run "Plan 3 days in Lisbon next week for a traveller from India with a 900 EUR budget."
uv run travel-planner config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
