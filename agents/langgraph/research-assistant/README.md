# 1. Research Assistant

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/research-assistant.md](../../../docs/agents/research-assistant.md)

Plans sub-questions, researches them on Wikipedia and arXiv, then writes a cited report.

```bash
cd agents/langgraph/research-assistant
uv sync
uv run research-assistant run "What are the main approaches to evaluating LLM agents?"
uv run research-assistant config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
