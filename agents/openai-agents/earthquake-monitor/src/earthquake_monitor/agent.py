"""Earthquake Monitor - USGS catalog + geocoding for radius searches."""

from __future__ import annotations

from datetime import UTC, datetime

from agents import Agent, Runner, function_tool

from agentkit import get_llm_config
from agentkit.adapters import openai_agents as oa
from agentkit.tools import geocode_place, recent_earthquakes, safe

AGENT = "earthquake-monitor"
EXAMPLE = "Any earthquakes above magnitude 4 near Tokyo in the last 30 days?"


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="lite")
    return Agent(
        name="Seismic monitor",
        instructions=(f"Current UTC time: {datetime.now(UTC):%Y-%m-%d %H:%M}. Report earthquakes from the USGS "
                      "catalog. For a place, geocode it first and search within ~500 km unless told otherwise. "
                      "Give a table (time UTC, magnitude, place, depth, tsunami flag, link) and a calm summary. "
                      "Say clearly when nothing matched."),
        tools=[function_tool(safe(geocode_place)), function_tool(safe(recent_earthquakes))],
        model=oa.model(cfg), model_settings=oa.model_settings(cfg),
    )


def run(prompt: str) -> str:
    return Runner.run_sync(build(), prompt, max_turns=10).final_output
