# 34. FX & Macro Function Agent

> **Stack:** LlamaIndex · **Default tier:** `fast` · **Full documentation:** [docs/agents/finance-function-agent.md](../../../docs/agents/finance-function-agent.md)

A LlamaIndex FunctionAgent that converts currencies, pulls historical FX and macro indicators.

```bash
cd agents/llamaindex/finance-function-agent
uv sync
uv run finance-function-agent run "How much is 2500 USD in INR today, and how did INR move vs USD over the last 30 days?"
uv run finance-function-agent config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
