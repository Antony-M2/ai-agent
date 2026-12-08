"""Travel Concierge - a triage agent hands off to weather, currency and holiday specialists."""

from __future__ import annotations

from datetime import date
from typing import Any

from agents import Agent, Runner, function_tool

from agentkit import get_llm_config
from agentkit.adapters import openai_agents as oa
from agentkit.tools import convert_currency, get_weather_for_place, public_holidays, safe

AGENT = "travel-concierge-handoffs"
EXAMPLE = "I'm flying to Tokyo next week: weather, 500 USD in JPY, and any public holidays?"


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    model, settings = oa.model(cfg), oa.model_settings(cfg)

    def specialist(name: str, instructions: str, tools: list[Any], handoff_description: str) -> Agent:
        return Agent(name=name, instructions=instructions, tools=[function_tool(safe(t)) for t in tools],
                     model=model, model_settings=settings, handoff_description=handoff_description)

    weather = specialist("Weather specialist", "Give a practical forecast summary with packing advice.",
                         [get_weather_for_place], "Weather forecasts for a destination")
    money = specialist("Currency specialist", "Convert amounts at the latest ECB rate; mention the rate date.",
                       [convert_currency], "Currency conversion and exchange rates")
    holidays = specialist(f"Holiday specialist", f"Today is {date.today()}. List public holidays in the "
                          "traveller's window and explain the impact (closures, crowds).",
                          [public_holidays], "Public holidays in a country")
    triage = Agent(
        name="Concierge",
        instructions=("You are a travel concierge. Answer each part of the request by handing off to the right "
                      "specialist. After a specialist answers, if parts remain, hand off again. "
                      "Finally combine everything into one friendly answer."),
        handoffs=[weather, money, holidays], model=model, model_settings=settings,
    )
    for specialist_agent in (weather, money, holidays):
        specialist_agent.handoffs = [triage]  # return to the concierge for remaining parts
    return triage


def run(prompt: str) -> str:
    result = Runner.run_sync(build(), prompt, max_turns=20)
    return f"_answered by: {result.last_agent.name}_\n\n{result.final_output}"
