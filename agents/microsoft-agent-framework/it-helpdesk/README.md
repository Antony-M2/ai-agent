# 46. IT Helpdesk Agent

> **Stack:** Microsoft Agent Framework · **Default tier:** `fast` · **Full documentation:** [docs/agents/it-helpdesk.md](../../../docs/agents/it-helpdesk.md)

Creates, searches and updates IT tickets in SQLite and suggests fixes from Stack Overflow.

```bash
cd agents/microsoft-agent-framework/it-helpdesk
uv sync
uv run it-helpdesk run "My VPN keeps disconnecting every 10 minutes on Windows. Please open a ticket."
uv run it-helpdesk config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
