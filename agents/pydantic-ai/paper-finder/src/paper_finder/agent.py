"""Academic Paper Finder - searches OpenAlex + arXiv and returns a typed, ranked reading list."""

from __future__ import annotations

from pydantic import BaseModel, Field
from pydantic_ai import Agent

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import lookup_doi, safe_tools, search_arxiv, search_openalex

AGENT = "paper-finder"
EXAMPLE = "Recent work on tool-using LLM agents evaluation"


class Paper(BaseModel):
    title: str
    authors: list[str] = Field(description="Up to 4 author names")
    year: int | None = None
    venue: str | None = None
    citations: int | None = Field(None, description="Citation count if known (OpenAlex)")
    url: str = Field(description="DOI, arXiv or OpenAlex link exactly as returned by a tool")
    why_relevant: str = Field(description="One sentence on why this paper matters for the topic")


class ReadingList(BaseModel):
    topic: str
    papers: list[Paper] = Field(description="5-8 papers, most important first", min_length=1, max_length=8)
    suggested_order: str = Field(description="How to read them: foundations first, then recent work")


def build() -> Agent[None, ReadingList]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), output_type=ReadingList, model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You are a research librarian. Search OpenAlex (good for highly cited work, use from_year for "
                      "recency) and arXiv (latest preprints) with 2-3 different queries, then pick the best 5-8 "
                      "papers. Only include papers that appeared in tool results; never invent metadata."),
        tools=safe_tools(search_openalex, search_arxiv, lookup_doi),
    )


def run(prompt: str) -> ReadingList:
    return build().run_sync(prompt).output
