"""ADK Weather & Time Agent - Google ADK's canonical first agent, backed by real APIs (Open-Meteo + tz database)."""

from __future__ import annotations

import asyncio

from google.adk.agents import LlmAgent

from agentkit import get_llm_config
from agentkit.adapters import adk
from agentkit.tools import current_time, geocode_place, get_weather_for_place, safe_tools

AGENT = "adk-weather-time"
EXAMPLE = "What's the weather and local time in New York and in Singapore?"


def build() -> LlmAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return LlmAgent(
        name="weather_time_agent", model=adk.model(cfg), generate_content_config=adk.generate_content_config(cfg),
        description="Answers questions about current weather, forecasts and local time in any city.",
        instruction=("For each city: call get_weather_for_place (its result includes the IANA timezone), then "
                     "current_time with that timezone. Reply with a short section per city: local time, current "
                     "conditions, today's high/low and rain chance."),
        tools=safe_tools(get_weather_for_place, current_time, geocode_place),
    )


async def arun(prompt: str) -> str:
    return (await adk.run_agent(build(), prompt, app_name=AGENT)).text


def run(prompt: str) -> str:
    return asyncio.run(arun(prompt))
