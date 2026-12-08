# 30. Stack Overflow Debugging Helper

> **Stack:** Pydantic AI · **Default tier:** `fast` · **Full documentation:** [docs/agents/stackoverflow-helper.md](../../../docs/agents/stackoverflow-helper.md)

Searches Stack Overflow for an error, reads accepted answers and proposes a fix with links.

```bash
cd agents/pydantic-ai/stackoverflow-helper
uv sync
uv run stackoverflow-helper run "TypeError: object of type 'NoneType' has no len() in pandas apply"
uv run stackoverflow-helper config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
