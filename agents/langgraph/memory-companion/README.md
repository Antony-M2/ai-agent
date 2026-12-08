# 10. Long-Term Memory Assistant

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/memory-companion.md](../../../docs/agents/memory-companion.md)

A chat assistant that remembers user facts across sessions using a LangGraph store and SQLite checkpoints.

```bash
cd agents/langgraph/memory-companion
uv sync
uv run memory-companion run "My name is Priya and I prefer vegetarian food. What should I cook tonight?"
uv run memory-companion config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
