# 16. Job Hunter Crew

> **Stack:** CrewAI · **Default tier:** `fast` · **Full documentation:** [docs/agents/job-hunter-crew.md](../../../docs/agents/job-hunter-crew.md)

Finds live jobs (HN 'Who is hiring?' + Remotive) that match a candidate profile and writes tailored application notes.

```bash
cd agents/crewai/job-hunter-crew
uv sync
uv run job-hunter-crew run "Python developer with 4 years of FastAPI and LLM experience"
uv run job-hunter-crew config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
