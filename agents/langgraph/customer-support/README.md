# 3. Customer Support Agent

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/customer-support.md](../../../docs/agents/customer-support.md)

Routes tickets (order status / policy question / escalation), looks up orders in SQLite, answers from the policy KB and asks a human before refunds.

```bash
cd agents/langgraph/customer-support
uv sync
uv run customer-support run "Hi, where is my order 1003? Also, can I return it if I don't like it?"
uv run customer-support config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
