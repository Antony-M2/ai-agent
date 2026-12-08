# 20. Crypto Market Analyst (Guardrails)

> **Stack:** OpenAI Agents SDK · **Default tier:** `fast` · **Full documentation:** [docs/agents/crypto-analyst.md](../../../docs/agents/crypto-analyst.md)

Answers crypto market questions with live data; an input guardrail blocks requests to execute trades.

```bash
cd agents/openai-agents/crypto-analyst
uv sync
uv run crypto-analyst run "How are the top 5 coins doing today?"
uv run crypto-analyst config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
