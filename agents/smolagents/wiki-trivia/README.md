# 36. Wikipedia Fact Finder

> **Stack:** smolagents (Hugging Face) · **Default tier:** `lite` · **Full documentation:** [docs/agents/wiki-trivia.md](../../../docs/agents/wiki-trivia.md)

A tool-calling agent that answers factual questions by searching and reading Wikipedia.

```bash
cd agents/smolagents/wiki-trivia
uv sync
uv run wiki-trivia run "In what year was the Eiffel Tower completed and how tall is it?"
uv run wiki-trivia config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
