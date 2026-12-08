# 13. Structured Web Extractor

> **Stack:** LangChain · **Default tier:** `lite` · **Full documentation:** [docs/agents/web-extractor.md](../../../docs/agents/web-extractor.md)

Fetches any web page and extracts a typed JSON record (entity, facts, dates, links) with structured output.

```bash
cd agents/langchain/web-extractor
uv sync
uv run web-extractor run "https://en.wikipedia.org/wiki/Python_(programming_language)"
uv run web-extractor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
