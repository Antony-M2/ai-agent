"""Clinical Trials Finder - dependency-injected search preferences + ClinicalTrials.gov v2 + typed output."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

from agentkit import env, get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import ToolError, search_clinical_trials
from agentkit.tools.health import DISCLAIMER

AGENT = "clinical-trials-finder"
EXAMPLE = "type 2 diabetes in India"


@dataclass
class SearchPrefs:
    """Injected into tools via RunContext.deps (set from env or code, not from the model)."""

    status: str = "RECRUITING"
    max_results: int = 6
    reading_level: str = "plain English for patients"


class Trial(BaseModel):
    nct_id: str
    title: str
    phase: str | None = None
    sponsor: str | None = None
    locations: list[str] = Field(description="Countries/cities relevant to the user's location")
    what_it_tests: str = Field(description="Intervention explained simply")
    who_can_join: str = Field(description="Key eligibility points, simplified")
    url: str


class TrialsBriefing(BaseModel):
    condition: str
    location: str
    trials: list[Trial]
    questions_to_ask_doctor: list[str]
    disclaimer: str = DISCLAIMER


def build() -> Agent[SearchPrefs, TrialsBriefing]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    agent = Agent(
        pai.model(cfg), deps_type=SearchPrefs, output_type=TrialsBriefing, model_settings=pai.model_settings(cfg),
        retries=2, name=AGENT,
        instructions=("Help patients find clinical trials. Split the request into condition and location, call "
                      "find_trials (retry with a broader condition or no location if nothing is found) and explain "
                      "only trials returned by the tool."),
    )

    @agent.instructions
    def reading_level(ctx: RunContext[SearchPrefs]) -> str:
        return f"Write for: {ctx.deps.reading_level}."

    @agent.tool
    def find_trials(ctx: RunContext[SearchPrefs], condition: str, location: str = "") -> list[dict] | dict:
        """Search ClinicalTrials.gov using the user's preferred status and result limit.

        Args:
            condition: Disease or condition, e.g. "type 2 diabetes".
            location: Country or city to filter by, empty for worldwide.
        """
        try:
            return search_clinical_trials(condition, status=ctx.deps.status, location=location,
                                          limit=ctx.deps.max_results)
        except ToolError as exc:
            return {"error": str(exc)}

    return agent


def run(prompt: str) -> TrialsBriefing:
    prefs = SearchPrefs(status=env("TRIALS_STATUS", "RECRUITING"), max_results=int(env("TRIALS_MAX", "6")))
    result = build().run_sync(prompt, deps=prefs).output
    result.disclaimer = DISCLAIMER
    return result
