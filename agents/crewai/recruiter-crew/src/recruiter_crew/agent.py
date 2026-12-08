"""Technical Recruiter Crew - GitHub screener -> interviewer, with a typed CandidateAssessment output.

Set ``RECRUITER_JOB`` to your job description (a default AI-engineer JD is used otherwise) and ``GITHUB_TOKEN``
for higher GitHub API limits.
"""

from __future__ import annotations

from typing import Any, Literal

from crewai import Agent, Crew, Process, Task
from pydantic import BaseModel, Field

from agentkit import env, get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import get_github_file, get_github_repo, get_github_user, search_github_repositories

AGENT = "recruiter-crew"
EXAMPLE = "Antony-M2"
DEFAULT_JOB = ("Senior Python AI Engineer: builds LLM agents and RAG systems in production (LangGraph or similar), "
               "strong API design (FastAPI), testing and CI, cloud deployment, clear documentation.")


class CandidateAssessment(BaseModel):
    github_login: str
    summary: str
    evidence: list[str] = Field(description="Concrete repos / facts found, each with a URL")
    skill_match: dict[str, Literal["strong", "some", "none", "unknown"]] = Field(
        description="Each key requirement of the job -> match level")
    gaps_or_unknowns: list[str]
    recommendation: Literal["advance", "maybe", "not a fit", "insufficient data"]
    interview_plan: list[str] = Field(description="5 targeted interview questions or exercises")


def config() -> Any:
    return get_llm_config(AGENT, default_tier="fast")


def build(llm: Any = None) -> Crew:
    llm = llm or lb.crewai_llm(config())
    screener = Agent(
        role="Technical Sourcer", llm=llm, max_iter=10, verbose=False,
        goal="Build an evidence-based picture of GitHub user {login}'s skills",
        backstory="An engineer-turned-recruiter who reads code and READMEs, never guesses, and notes missing data.",
        tools=lb.crewai_tools(get_github_user, search_github_repositories, get_github_repo, get_github_file),
    )
    interviewer = Agent(
        role="Hiring Manager", llm=llm, verbose=False,
        goal="Assess fit against the job and plan the interview",
        backstory="A fair hiring manager who separates evidence from assumptions.",
    )
    screen = Task(agent=screener, description="Screen GitHub user {login}: profile, top repositories (search "
                  "'user:{login}' sorted by stars), languages, activity, and READMEs of the 2 most relevant repos. "
                  "If an API call fails, record that the data is unavailable.",
                  expected_output="Evidence notes with repo URLs and a list of what could not be checked.")
    assess = Task(agent=interviewer, context=[screen], output_pydantic=CandidateAssessment,
                  description="Job description: {job}\n\nAssess the candidate against each requirement using only the "
                              "evidence, then propose 5 interview questions that probe the gaps.",
                  expected_output="A CandidateAssessment JSON object.")
    return Crew(agents=[screener, interviewer], tasks=[screen, assess], process=Process.sequential, verbose=False,
                tracing=False)


def run(prompt: str) -> CandidateAssessment | str:
    result = lb.crewai_kickoff(config(), build, {"login": prompt.strip().lstrip("@"),
                                                 "job": env("RECRUITER_JOB", DEFAULT_JOB)})
    return result.pydantic or result.raw
