"""Wikipedia Fact Finder - a smolagents ToolCallingAgent that searches and reads Wikipedia to answer questions."""

from __future__ import annotations

from smolagents import ToolCallingAgent

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import get_wikipedia_page, search_wikipedia

AGENT = "wiki-trivia"
EXAMPLE = "In what year was the Eiffel Tower completed and how tall is it?"


def build() -> ToolCallingAgent:
    cfg = get_llm_config(AGENT, default_tier="lite")
    return ToolCallingAgent(
        tools=lb.smolagents_tools(search_wikipedia, get_wikipedia_page), model=lb.smolagents_model(cfg),
        max_steps=8, verbosity_level=lb.smolagents_verbosity(), name="wiki_trivia",
        instructions=("Answer factual questions using Wikipedia only: search, read the most relevant page, and give "
                      "a short answer that includes the page URL. If pages disagree, say so."),
    )


def run(prompt: str) -> str:
    return str(build().run(prompt))
