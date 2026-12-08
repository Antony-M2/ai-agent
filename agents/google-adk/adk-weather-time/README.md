# 43. ADK Weather & Time Agent

> **Stack:** Google ADK · **Default tier:** `fast` · **Full documentation:** [docs/agents/adk-weather-time.md](../../../docs/agents/adk-weather-time.md)

Google ADK's canonical agent: weather + local time for any city, with real APIs.

```bash
cd agents/google-adk/adk-weather-time
uv sync
uv run adk-weather-time run "What's the weather and local time in New York and in Singapore?"
uv run adk-weather-time config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
