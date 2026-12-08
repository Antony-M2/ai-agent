# 42. Fact Checker

> **Stack:** Agno · **Default tier:** `fast` · **Full documentation:** [docs/agents/fact-checker.md](../../../docs/agents/fact-checker.md)

Breaks a claim into verifiable statements, checks each against Wikipedia and returns a typed verdict.

```bash
cd agents/agno/fact-checker
uv sync
uv run fact-checker run "The Great Wall of China is visible from the Moon with the naked eye."
uv run fact-checker config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
