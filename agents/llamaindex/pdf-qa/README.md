# 32. PDF Question Answering

> **Stack:** LlamaIndex · **Default tier:** `fast` · **Full documentation:** [docs/agents/pdf-qa.md](../../../docs/agents/pdf-qa.md)

Loads PDFs, chunks them with sentence splitting, and answers questions with page citations.

```bash
cd agents/llamaindex/pdf-qa
uv sync
uv run pdf-qa run "What is the refund window and who approves exceptions?"
uv run pdf-qa config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
