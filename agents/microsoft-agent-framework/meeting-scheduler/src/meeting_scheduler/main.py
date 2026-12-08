"""Command-line entry point: `uv run meeting-scheduler run "..."`."""

from agentkit.runtime import make_cli

from meeting_scheduler.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Meeting Scheduler: Schedules meetings in an iCalendar (.ics) file, avoiding conflicts, weekends and public holidays in each attendee's country.")

if __name__ == "__main__":
    app()
