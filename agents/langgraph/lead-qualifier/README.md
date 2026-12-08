# 8. B2B Lead Qualifier

> **Stack:** LangGraph · **Default tier:** `fast` · **Full documentation:** [docs/agents/lead-qualifier.md](../../../docs/agents/lead-qualifier.md)

Researches a company (Wikipedia, GitHub org, Hacker News mentions) and scores it against an ideal customer profile.

```bash
cd agents/langgraph/lead-qualifier
uv sync
uv run lead-qualifier run "Hugging Face"
uv run lead-qualifier config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
