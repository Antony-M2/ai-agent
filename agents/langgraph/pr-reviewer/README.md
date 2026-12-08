# 4. GitHub PR Reviewer

> **Stack:** LangGraph · **Default tier:** `balanced` · **Full documentation:** [docs/agents/pr-reviewer.md](../../../docs/agents/pr-reviewer.md)

Fetches a real pull request diff from GitHub and produces a structured code review (bugs, risks, suggestions).

```bash
cd agents/langgraph/pr-reviewer
uv sync
uv run pr-reviewer run "Antony-M2/ai-agent@d391d30...bea9ca5"
uv run pr-reviewer config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
