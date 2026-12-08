"""SEO Content Writer Crew - researcher -> SEO strategist -> writer, each task receiving earlier tasks as context."""

from __future__ import annotations

from typing import Any

from crewai import Agent, Crew, Process, Task

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import get_stackoverflow_answer, get_wikipedia_page, search_stackoverflow, search_wikipedia

AGENT = "content-writer-crew"
EXAMPLE = "Getting started with vector databases"


def config() -> Any:
    return get_llm_config(AGENT, default_tier="fast")


def build(llm: Any = None) -> Crew:
    llm = llm or lb.crewai_llm(config())
    researcher = Agent(
        role="Technical Researcher", llm=llm, max_iter=8, verbose=False,
        goal="Gather accurate facts and real developer questions about {topic}",
        backstory="A developer advocate who checks every claim against sources.",
        tools=lb.crewai_tools(search_wikipedia, get_wikipedia_page, search_stackoverflow, get_stackoverflow_answer),
    )
    strategist = Agent(
        role="SEO Strategist", llm=llm, verbose=False,
        goal="Design a search-optimised outline for {topic}",
        backstory="An SEO lead who structures content around search intent and the questions people really ask.",
    )
    writer = Agent(
        role="Content Writer", llm=llm, verbose=False,
        goal="Write an engaging, accurate blog post about {topic}",
        backstory="A technical writer known for clear explanations and practical examples.",
    )
    research = Task(agent=researcher, description="Research {topic}: definitions, how it works, main tools, and the "
                    "most common developer questions on Stack Overflow.",
                    expected_output="Research notes with source URLs, plus a list of 5 real developer questions.")
    outline = Task(agent=strategist, context=[research],
                   description="Create the SEO plan for {topic}: primary keyword, 4 secondary keywords, title (<60 "
                               "chars), meta description (<155 chars) and an H2/H3 outline that answers the "
                               "developer questions.",
                   expected_output="SEO plan with keywords, title, meta description and outline.")
    post = Task(agent=writer, context=[research, outline], markdown=True,
                description="Write the blog post following the outline exactly; include a small code or config "
                            "example where useful, an FAQ section from the developer questions, and sources.",
                expected_output="A ~900-word markdown blog post starting with the title and meta description.")
    return Crew(agents=[researcher, strategist, writer], tasks=[research, outline, post],
                process=Process.sequential, verbose=False, tracing=False)


def run(prompt: str) -> str:
    return lb.crewai_kickoff(config(), build, {"topic": prompt}).raw
