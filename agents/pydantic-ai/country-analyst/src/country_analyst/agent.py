"""Country Economic Briefing - country facts + World Bank indicators (parallel tool calls) -> typed briefing."""

from __future__ import annotations

from pydantic import BaseModel, Field
from pydantic_ai import Agent

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import get_country_info, get_world_bank_indicator, safe_tools

AGENT = "country-analyst"
EXAMPLE = "Vietnam"


class Indicator(BaseModel):
    name: str
    latest_value: str = Field(description="Formatted with units, e.g. '$430.0B' or '6.1%'")
    year: int
    trend: str = Field(description="rising / falling / stable over the period, with numbers")


class CountryBriefing(BaseModel):
    country: str
    capital: str
    region: str
    population: str
    currencies: list[str]
    languages: list[str]
    indicators: list[Indicator]
    strengths: list[str]
    risks: list[str]
    market_entry_takeaway: str
    sources: list[str] = ["https://github.com/mledoze/countries", "https://data.worldbank.org"]


def build() -> Agent[None, CountryBriefing]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), output_type=CountryBriefing, model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You are an economist. First call get_country_info. Then, IN PARALLEL in a single step, call "
                      "get_world_bank_indicator for gdp, gdp_growth, gdp_per_capita, inflation and unemployment "
                      "using the ISO3 code. Base every number on tool output and state the year."),
        tools=safe_tools(get_country_info, get_world_bank_indicator),
    )


def run(prompt: str) -> CountryBriefing:
    return build().run_sync(prompt).output
