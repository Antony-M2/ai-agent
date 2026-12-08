"""Fact Checker - Agno Agent with Wikipedia tools and a typed output_schema verdict per statement."""

from __future__ import annotations

from typing import Literal

from agno.agent import Agent
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import agno as ag
from agentkit.tools import get_wikipedia_page, safe_tools, search_wikipedia

AGENT = "fact-checker"
EXAMPLE = "The Great Wall of China is visible from the Moon with the naked eye."

Verdict = Literal["true", "mostly true", "misleading", "false", "unverifiable"]


class StatementCheck(BaseModel):
    statement: str = Field(description="One atomic, verifiable statement from the claim")
    verdict: Verdict
    evidence: str = Field(description="Quote or close paraphrase from the source")
    source_url: str


class FactCheck(BaseModel):
    claim: str
    statements: list[StatementCheck]
    overall_verdict: Verdict
    explanation: str = Field(description="2-3 sentences for a general reader")


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        name="Fact Checker", **ag.agent_kwargs(cfg), tools=safe_tools(search_wikipedia, get_wikipedia_page),
        output_schema=FactCheck, tool_call_limit=8,
        instructions=["Split the claim into atomic statements. For each, search Wikipedia and read the most "
                      "relevant page; judge it ONLY on what the page says and quote the evidence.",
                      "Use 'unverifiable' when Wikipedia does not address it."],
    )


def run(prompt: str) -> FactCheck:
    return build().run(prompt).content
