# 19. Travel Concierge (Handoffs)

> **Stack:** OpenAI Agents SDK · **Default tier:** `fast` · **Full documentation:** [docs/agents/travel-concierge-handoffs.md](../../../docs/agents/travel-concierge-handoffs.md)

A triage agent hands off to weather, currency and holiday specialists.

```bash
cd agents/openai-agents/travel-concierge-handoffs
uv sync
uv run travel-concierge-handoffs run "I'm flying to Tokyo next week: weather, 500 USD in JPY, and any public holidays?"
uv run travel-concierge-handoffs config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
