# 40. Research Team (Agno Team)

> **Stack:** Agno · **Default tier:** `fast` · **Full documentation:** [docs/agents/research-team.md](../../../docs/agents/research-team.md)

An Agno Team coordinating a web researcher, an academic researcher and an editor.

```bash
cd agents/agno/research-team
uv sync
uv run research-team run "State of small language models in 2026"
uv run research-team config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
