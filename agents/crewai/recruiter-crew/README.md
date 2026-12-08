# 18. Technical Recruiter Crew

> **Stack:** CrewAI · **Default tier:** `fast` · **Full documentation:** [docs/agents/recruiter-crew.md](../../../docs/agents/recruiter-crew.md)

Screens a candidate's GitHub presence against a job description and writes an interview plan.

```bash
cd agents/crewai/recruiter-crew
uv sync
uv run recruiter-crew run "Antony-M2"
uv run recruiter-crew config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
