"""Market Research Crew - researcher -> analyst -> writer (sequential CrewAI process) on live public data."""

from __future__ import annotations

from typing import Any

from crewai import Agent, Crew, Process, Task

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import (
    get_country_info,
    get_wikipedia_page,
    get_world_bank_indicator,
    search_hackernews,
    search_wikipedia,
)

AGENT = "market-research-crew"
EXAMPLE = "Electric vehicles in India"


def config() -> Any:
    return get_llm_config(AGENT, default_tier="fast")


def build(llm: Any = None) -> Crew:
    llm = llm or lb.crewai_llm(config())
    researcher = Agent(
        role="Market Researcher", llm=llm, max_iter=8, verbose=False,
        goal="Collect facts about the {topic} market: players, history, adoption, recent news",
        backstory="A meticulous analyst who only reports facts found in sources and always keeps the URLs.",
        tools=lb.crewai_tools(search_wikipedia, get_wikipedia_page, search_hackernews),
    )
    analyst = Agent(
        role="Macro & Data Analyst", llm=llm, max_iter=8, verbose=False,
        goal="Quantify the market environment for {topic} with World Bank indicators",
        backstory="An economist who turns indicators into implications for a market.",
        tools=lb.crewai_tools(get_country_info, get_world_bank_indicator),
    )
    writer = Agent(
        role="Report Writer", llm=llm, verbose=False,
        goal="Write a decision-ready market report on {topic}",
        backstory="A former consultant who writes crisp, structured reports with sources.",
    )
    research = Task(agent=researcher, description="Research the market: {topic}. Cover key companies, adoption, "
                    "regulation/policy and the latest news (Hacker News, sorted by date).",
                    expected_output="Bullet-point research notes with a URL for every fact.")
    analysis = Task(agent=analyst, context=[research],
                    description="For the country/region of {topic}, pull GDP growth, GDP per capita, inflation and "
                                "population from the World Bank and explain what they mean for the market.",
                    expected_output="A short analysis with the indicator values (with years) and implications.")
    report = Task(agent=writer, context=[research, analysis], markdown=True,
                  description="Write the market report on {topic}: executive summary, market overview, key players, "
                              "macro environment (with numbers), opportunities, risks, sources.",
                  expected_output="A markdown report of 500-800 words ending with a Sources list of URLs.")
    return Crew(agents=[researcher, analyst, writer], tasks=[research, analysis, report],
                process=Process.sequential, verbose=False, tracing=False)


def run(prompt: str) -> str:
    return lb.crewai_kickoff(config(), build, {"topic": prompt}).raw
