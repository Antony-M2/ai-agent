# 22. Book Recommender

> **Stack:** OpenAI Agents SDK · **Default tier:** `lite` · **Full documentation:** [docs/agents/book-recommender.md](../../../docs/agents/book-recommender.md)

Recommends books from Open Library based on the reader's taste, with reasons.

```bash
cd agents/openai-agents/book-recommender
uv sync
uv run book-recommender run "I loved 'Sapiens' and 'Thinking, Fast and Slow'. What next?"
uv run book-recommender config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
