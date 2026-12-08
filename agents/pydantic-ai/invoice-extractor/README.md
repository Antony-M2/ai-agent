# 28. Invoice Data Extractor

> **Stack:** Pydantic AI · **Default tier:** `lite` · **Full documentation:** [docs/agents/invoice-extractor.md](../../../docs/agents/invoice-extractor.md)

Extracts typed invoice fields and line items from PDF or text invoices and validates totals.

```bash
cd agents/pydantic-ai/invoice-extractor
uv sync
uv run invoice-extractor run "sample"
uv run invoice-extractor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
