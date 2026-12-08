# 37. GitHub Repository Analyst

> **Stack:** smolagents (Hugging Face) · **Default tier:** `fast` · **Full documentation:** [docs/agents/github-repo-analyst.md](../../../docs/agents/github-repo-analyst.md)

Analyses a repository's health: activity, releases, open PRs, README - and writes an assessment.

```bash
cd agents/smolagents/github-repo-analyst
uv sync
uv run github-repo-analyst run "Antony-M2/ai-agent"
uv run github-repo-analyst config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
