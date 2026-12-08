# 6. Deep Research (Supervisor Multi-Agent)

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/deep-research-supervisor.md](../../../docs/agents/deep-research-supervisor.md)

A supervisor delegates to specialist sub-agents (encyclopedia, academic, tech-news) and merges their findings.

```bash
cd agents/langgraph/deep-research-supervisor
uv sync
uv run deep-research-supervisor run "Give me a briefing on the Model Context Protocol: what it is, adoption and open research questions."
uv run deep-research-supervisor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
