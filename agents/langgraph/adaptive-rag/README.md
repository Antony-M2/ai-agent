# 9. Adaptive RAG over Docs

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/adaptive-rag.md](../../../docs/agents/adaptive-rag.md)

Embeds this repo's documentation with Gemini embeddings, grades retrieved chunks, rewrites the query and retries before answering with sources.

```bash
cd agents/langgraph/adaptive-rag
uv sync
uv run adaptive-rag run "How do I switch every agent to Groq but keep one agent on Gemini?"
uv run adaptive-rag config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
