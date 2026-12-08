# 47. Meeting Scheduler

> **Stack:** Microsoft Agent Framework · **Default tier:** `fast` · **Full documentation:** [docs/agents/meeting-scheduler.md](../../../docs/agents/meeting-scheduler.md)

Schedules meetings in an iCalendar (.ics) file, avoiding conflicts, weekends and public holidays in each attendee's country.

```bash
cd agents/microsoft-agent-framework/meeting-scheduler
uv sync
uv run meeting-scheduler run "Book a 45 minute sync with Ana (Portugal) and Raj (India) next week."
uv run meeting-scheduler config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
