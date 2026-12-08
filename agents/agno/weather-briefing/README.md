# 41. Weather Briefing with Memory

> **Stack:** Agno · **Default tier:** `lite` · **Full documentation:** [docs/agents/weather-briefing.md](../../../docs/agents/weather-briefing.md)

Gives weather briefings and remembers the user's home city between sessions (Agno user memories).

```bash
cd agents/agno/weather-briefing
uv sync
uv run weather-briefing run "I live in Chennai. Should I carry an umbrella tomorrow?"
uv run weather-briefing config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
