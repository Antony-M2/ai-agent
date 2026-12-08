# 24. Academic Paper Finder

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/paper-finder.md](../../../docs/agents/paper-finder.md)

Finds and ranks papers on a topic from OpenAlex and arXiv, returning a typed reading list.

```bash
cd agents/pydantic-ai/paper-finder
uv sync
uv run paper-finder run "Recent work on tool-using LLM agents evaluation"
uv run paper-finder config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
