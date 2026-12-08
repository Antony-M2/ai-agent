# 33. Hybrid Search RAG (BM25 + Vectors)

> **Stack:** LlamaIndex · **Default tier:** `fast` · **Full documentation:** [docs/agents/hybrid-search-rag.md](../../../docs/agents/hybrid-search-rag.md)

Fuses BM25 keyword retrieval with vector retrieval (reciprocal rank fusion) over Wikipedia articles.

```bash
cd agents/llamaindex/hybrid-search-rag
uv sync
uv run hybrid-search-rag run "Which programming language was created by Guido van Rossum and what is its typing discipline?"
uv run hybrid-search-rag config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
