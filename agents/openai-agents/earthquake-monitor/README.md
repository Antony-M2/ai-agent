# 23. Earthquake Monitor

> **Stack:** OpenAI Agents SDK · **Default tier:** `lite` · **Full documentation:** [docs/agents/earthquake-monitor.md](../../../docs/agents/earthquake-monitor.md)

Reports recent significant earthquakes globally or near a place, with tsunami flags.

```bash
cd agents/openai-agents/earthquake-monitor
uv sync
uv run earthquake-monitor run "Any earthquakes above magnitude 4 near Tokyo in the last 30 days?"
uv run earthquake-monitor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
