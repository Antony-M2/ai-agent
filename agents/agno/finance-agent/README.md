# 39. Personal Finance Assistant

> **Stack:** Agno · **Default tier:** `fast` · **Full documentation:** [docs/agents/finance-agent.md](../../../docs/agents/finance-agent.md)

Answers money questions with live FX and crypto data; remembers the conversation in SQLite.

```bash
cd agents/agno/finance-agent
uv sync
uv run finance-agent run "I have 1000 GBP. What is it in EUR and how much bitcoin would that buy?"
uv run finance-agent config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
