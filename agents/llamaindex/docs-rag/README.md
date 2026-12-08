# 31. Docs RAG Q&A

> **Stack:** LlamaIndex · **Default tier:** `fast` · **Full documentation:** [docs/agents/docs-rag.md](../../../docs/agents/docs-rag.md)

Indexes a folder of markdown docs with Gemini embeddings (persisted to disk) and answers with citations.

```bash
cd agents/llamaindex/docs-rag
uv sync
uv run docs-rag run "What frameworks are used in this repository and how many agents use each?"
uv run docs-rag config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
