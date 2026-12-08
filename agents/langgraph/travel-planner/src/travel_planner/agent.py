"""Travel Planner - a ReAct agent (``langchain.agents.create_agent``) with live travel tools."""

from __future__ import annotations

from datetime import date
from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import (
    convert_currency,
    current_time,
    geocode_place,
    get_country_info,
    get_weather_forecast,
    public_holidays,
    safe_tools,
    search_wikipedia,
)

AGENT = "travel-planner"
EXAMPLE = "Plan 3 days in Lisbon next week for a traveller from India with a 900 EUR budget."

SYSTEM = f"""You are an expert travel planner. Today is {date.today():%A %d %B %Y}.
Always use the tools: geocode the destination, check the weather forecast for the travel dates,
check public holidays (closures / crowds), country facts (currency, language, plugs/timezone) and convert
the budget into the traveller's home currency. Then produce a day-by-day markdown itinerary with
morning / afternoon / evening, weather-aware suggestions, a budget table and practical tips.
If a tool fails, say what you could not verify."""


def build() -> Any:
    cfg = get_llm_config(AGENT, default_tier="fast")
    tools = safe_tools(geocode_place, get_weather_forecast, public_holidays, get_country_info,
                       convert_currency, current_time, search_wikipedia)
    return create_agent(lc.chat_model(cfg), tools=tools, system_prompt=SYSTEM,
                        middleware=lc.agent_middleware(cfg), name=AGENT)


def run(prompt: str) -> str:
    result = build().invoke({"messages": [HumanMessage(prompt)]}, {"recursion_limit": 40})
    return lc.text(result["messages"][-1])
