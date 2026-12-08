# 50. DSPy ReAct Research Q&A

> **Stack:** DSPy · **Default tier:** `fast` · **Full documentation:** [docs/agents/dspy-research-qa.md](../../../docs/agents/dspy-research-qa.md)

A DSPy ReAct program grounded in Wikipedia, with a small evaluation set and metric.

```bash
cd agents/dspy/dspy-research-qa
uv sync
uv run dspy-research-qa run "Who directed the film that won the Academy Award for Best Picture in 2020?"
uv run dspy-research-qa config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
