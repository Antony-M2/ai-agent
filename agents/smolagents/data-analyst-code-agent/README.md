# 35. CSV Data Analyst (Code Agent)

> **Stack:** smolagents (Hugging Face) · **Default tier:** `fast` · **Full documentation:** [docs/agents/data-analyst-code-agent.md](../../../docs/agents/data-analyst-code-agent.md)

Writes and runs pandas code in smolagents' sandboxed local executor to answer questions about a CSV.

```bash
cd agents/smolagents/data-analyst-code-agent
uv sync
uv run data-analyst-code-agent run "Which region has the highest average order value, and what is the month-over-month trend?"
uv run data-analyst-code-agent config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
