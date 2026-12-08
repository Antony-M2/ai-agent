# 45. ADK Content Pipeline

> **Stack:** Google ADK · **Default tier:** `fast` · **Full documentation:** [docs/agents/adk-content-pipeline.md](../../../docs/agents/adk-content-pipeline.md)

SequentialAgent: researcher -> writer -> editor, passing state via output_key.

```bash
cd agents/google-adk/adk-content-pipeline
uv sync
uv run adk-content-pipeline run "The history of the Python programming language"
uv run adk-content-pipeline config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
