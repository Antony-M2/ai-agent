"""Structured Web Extractor - fetch a page and extract a typed record with structured output."""

from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import fetch_url

AGENT = "web-extractor"
EXAMPLE = "https://en.wikipedia.org/wiki/Python_(programming_language)"


class KeyFact(BaseModel):
    label: str
    value: str


class PageRecord(BaseModel):
    """Normalised record extracted from a web page."""

    entity: str = Field(description="Main subject of the page")
    entity_type: str = Field(description="e.g. company, person, product, programming language, event")
    summary: str = Field(description="2-3 sentence neutral summary")
    key_facts: list[KeyFact] = Field(description="Up to 10 concrete facts (numbers, dates, names)")
    important_dates: list[str] = Field(default_factory=list, description="ISO dates or years with what happened")
    related_entities: list[str] = Field(default_factory=list)
    source_url: str


def build() -> Any:
    return lc.structured_model(get_llm_config(AGENT, default_tier="lite"), PageRecord)


def extract(url: str) -> PageRecord:
    page = fetch_url(url, max_chars=15000)
    return build().invoke([
        SystemMessage("Extract a faithful structured record from the page text. Only use facts present in the text."),
        HumanMessage(f"URL: {page['url']}\nTitle: {page['title']}\n\n{page['text']}"),
    ])


def run(prompt: str) -> PageRecord:
    return extract(prompt.strip())
