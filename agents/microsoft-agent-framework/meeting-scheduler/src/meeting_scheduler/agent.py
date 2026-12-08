"""Meeting Scheduler - Microsoft Agent Framework Agent that books meetings in a local .ics calendar, respecting
attendees' time zones, working hours, weekends, public holidays (Nager.Date) and existing events."""

from __future__ import annotations

import asyncio

from agent_framework import Agent

from agentkit import get_llm_config
from agentkit.adapters import maf
from agentkit.tools import current_time, safe_tools
from meeting_scheduler.calendar_store import create_event, find_free_slots, list_events, organiser_tz

AGENT = "meeting-scheduler"
EXAMPLE = "Book a 45 minute sync with Ana (Portugal) and Raj (India) next week."


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        name="MeetingScheduler", **maf.agent_kwargs(cfg),
        tools=safe_tools(current_time, list_events, find_free_slots, create_event),
        instructions=(f"You schedule meetings for an organiser in timezone {organiser_tz()}. Steps: get today's date "
                      "with current_time; work out the date range (\"next week\" = Monday-Friday of next week); "
                      "map each attendee's country to an IANA timezone and ISO country code; call find_free_slots; "
                      "book the EARLIEST slot with create_event (unless the user asked for something specific). "
                      "Reply with the booked time in every attendee's local time, any holidays that were skipped, "
                      "and two alternative slots."),
    )


def run(prompt: str) -> str:
    return asyncio.run(build().run(prompt)).text
