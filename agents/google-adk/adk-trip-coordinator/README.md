# 44. ADK Multi-Agent Trip Coordinator

> **Stack:** Google ADK · **Default tier:** `fast` · **Full documentation:** [docs/agents/adk-trip-coordinator.md](../../../docs/agents/adk-trip-coordinator.md)

A coordinator agent transfers to destination-research and logistics sub-agents.

```bash
cd agents/google-adk/adk-trip-coordinator
uv sync
uv run adk-trip-coordinator run "Plan a long weekend in Kyoto in April from the US"
uv run adk-trip-coordinator config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
