"""Job Hunter Crew - sourcer (HN "Who is hiring?" + Remotive) -> matcher -> application coach."""

from __future__ import annotations

from typing import Any

from crewai import Agent, Crew, Process, Task

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import fetch_url, search_hn_jobs, search_remote_jobs

AGENT = "job-hunter-crew"
EXAMPLE = "Python developer with 4 years of FastAPI and LLM experience"


def config() -> Any:
    return get_llm_config(AGENT, default_tier="fast")


def build(llm: Any = None) -> Crew:
    llm = llm or lb.crewai_llm(config())
    sourcer = Agent(
        role="Job Sourcer", llm=llm, max_iter=8, verbose=False,
        goal="Find live remote job postings that fit: {profile}",
        backstory="A recruiter who knows how to search job boards with several keyword variations.",
        tools=lb.crewai_tools(search_hn_jobs, search_remote_jobs),
    )
    matcher = Agent(
        role="Job Matcher", llm=llm, verbose=False,
        goal="Rank the postings by fit for the candidate: {profile}",
        backstory="A hiring manager who scores fit on skills, seniority and location constraints honestly.",
    )
    coach = Agent(
        role="Application Coach", llm=llm, max_iter=6, verbose=False,
        goal="Help the candidate apply to the best matches",
        backstory="A career coach who writes specific, non-generic application advice.",
        tools=lb.crewai_tools(fetch_url),
    )
    source = Task(agent=sourcer, description="Find jobs for the profile '{profile}': search the latest Hacker News "
                  "'Who is hiring?' thread with 3+ different keyword queries (main language, framework, 'LLM'/'AI', "
                  "remote_only=true), and also check the Remotive feed.",
                  expected_output="Up to 12 unique postings: title, company, location, salary if given, URL.")
    match = Task(agent=matcher, context=[source],
                 description="Score each posting 1-10 for fit with '{profile}'. Drop anything below 6 (e.g. non-"
                             "engineering roles) and keep the top 5 with reasons.",
                 expected_output="A ranked table of the top 5 postings with score, reasons and URL.")
    coach_task = Task(agent=coach, context=[match], markdown=True,
                      description="For the top 3 postings, write tailored application notes: which experience to "
                                  "highlight, a 3-sentence cover note opening, and 2 likely interview questions.",
                      expected_output="Markdown: the ranked table, then a section per top-3 job with the notes.")
    return Crew(agents=[sourcer, matcher, coach], tasks=[source, match, coach_task], process=Process.sequential,
                verbose=False, tracing=False)


def run(prompt: str) -> str:
    return lb.crewai_kickoff(config(), build, {"profile": prompt}).raw
