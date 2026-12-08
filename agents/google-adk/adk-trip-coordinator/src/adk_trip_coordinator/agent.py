"""ADK Multi-Agent Trip Coordinator - a coordinator LlmAgent that transfers control to specialist sub-agents.

ADK's agent transfer (``transfer_to_agent``) moves the conversation between agents in the hierarchy; each
specialist hands back to the coordinator, which writes the final plan.
"""

from __future__ import annotations

import asyncio

from google.adk.agents import LlmAgent

from agentkit import get_llm_config
from agentkit.adapters import adk
from agentkit.tools import (
    convert_currency,
    current_time,
    get_weather_for_place,
    get_wikipedia_page,
    public_holidays,
    safe_tools,
    search_wikipedia,
)

AGENT = "adk-trip-coordinator"
EXAMPLE = "Plan a long weekend in Kyoto in April from the US"


def build() -> LlmAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    common = {"model": adk.model(cfg), "generate_content_config": adk.generate_content_config(cfg)}
    destination = LlmAgent(
        name="destination_researcher", **common,
        description="Researches a destination: highlights, neighbourhoods, culture and the current weather outlook.",
        instruction=("Research the destination with Wikipedia (read the main page) and get the weather outlook. "
                     "Write concise notes with must-see places and seasonal tips, then transfer back to "
                     "trip_coordinator."),
        tools=safe_tools(search_wikipedia, get_wikipedia_page, get_weather_for_place),
    )
    logistics = LlmAgent(
        name="logistics_planner", **common,
        description="Checks public holidays, currency conversion and local time for a trip.",
        instruction=("Check public holidays in the destination country for the travel month (crowds!), convert a "
                     "sample budget from the traveller's currency and note the time difference. Write concise "
                     "notes, then transfer back to trip_coordinator."),
        tools=safe_tools(public_holidays, convert_currency, current_time),
    )
    return LlmAgent(
        name="trip_coordinator", **common, sub_agents=[destination, logistics],
        description="Plans trips by delegating research and logistics to specialists.",
        instruction=("You coordinate trip planning. First transfer to destination_researcher. When it hands back, "
                     "transfer to logistics_planner. When both have reported, write the final plan in markdown: "
                     "overview, day-by-day itinerary, budget & currency, holidays/crowds, weather/packing."),
    )


async def arun(prompt: str) -> str:
    result = await adk.run_agent(build(), prompt, app_name=AGENT)
    return f"{result.text}\n\n_Agent transfers: {' -> '.join(result.authors)}_"


def run(prompt: str) -> str:
    return asyncio.run(arun(prompt))
