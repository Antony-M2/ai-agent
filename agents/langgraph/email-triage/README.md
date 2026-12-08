# 7. Inbox Triage & Reply Drafter

> **Stack:** LangGraph · **Default tier:** `lite` · **Full documentation:** [docs/agents/email-triage.md](../../../docs/agents/email-triage.md)

Classifies every email in a mailbox (.eml files), extracts action items and drafts replies, persisting state in SQLite.

```bash
cd agents/langgraph/email-triage
uv sync
uv run email-triage run "inbox"
uv run email-triage config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
