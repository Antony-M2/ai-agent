# 11. Tech News Digest

> **Stack:** LangChain · **Default tier:** `lite` · **Full documentation:** [docs/agents/news-digest.md](../../../docs/agents/news-digest.md)

Collects today's Hacker News front page plus topic searches and writes a categorised digest.

```bash
cd agents/langchain/news-digest
uv sync
uv run news-digest run "AI agents and developer tools"
uv run news-digest config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
