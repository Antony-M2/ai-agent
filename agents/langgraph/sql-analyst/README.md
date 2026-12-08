# 2. SQL Data Analyst

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/sql-analyst.md](../../../docs/agents/sql-analyst.md)

Answers business questions by writing, executing and self-correcting SQL on a SQLite sales database.

```bash
cd agents/langgraph/sql-analyst
uv sync
uv run sql-analyst run "Which 3 product categories had the highest revenue in 2025, and what was each one's share?"
uv run sql-analyst config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
