"""Deep Research - a supervisor agent that delegates to specialist sub-agents (agents-as-tools)."""

from __future__ import annotations

from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import (
    get_wikipedia_page,
    safe_tools,
    search_arxiv,
    search_hackernews,
    search_openalex,
    search_wikipedia,
)

AGENT = "deep-research-supervisor"
EXAMPLE = ("Give me a briefing on the Model Context Protocol: what it is, adoption and open research questions.")


def _specialist(name: str, prompt: str, tools: list[Any]) -> Any:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return create_agent(lc.chat_model(cfg), tools=safe_tools(*tools), system_prompt=prompt,
                        middleware=lc.agent_middleware(cfg), name=name)


def build() -> Any:
    encyclopedia = _specialist(
        "encyclopedia_researcher",
        "Research background and definitions on Wikipedia. Return concise bullet facts with article URLs.",
        [search_wikipedia, get_wikipedia_page])
    academic = _specialist(
        "academic_researcher",
        "Find the most relevant recent papers (arXiv, OpenAlex). Return title, year, one-line finding, link.",
        [search_arxiv, search_openalex])
    industry = _specialist(
        "industry_analyst",
        "Gauge industry adoption and developer sentiment from Hacker News discussions. Cite story links.",
        [search_hackernews])

    def delegate(agent: Any, task: str) -> str:
        result = agent.invoke({"messages": [HumanMessage(task)]}, {"recursion_limit": 25})
        return lc.text(result["messages"][-1])

    @tool
    def ask_encyclopedia_researcher(task: str) -> str:
        """Delegate a background / definitions research task to the encyclopedia specialist."""
        return delegate(encyclopedia, task)

    @tool
    def ask_academic_researcher(task: str) -> str:
        """Delegate a literature / papers research task to the academic specialist."""
        return delegate(academic, task)

    @tool
    def ask_industry_analyst(task: str) -> str:
        """Delegate an adoption / market / developer-sentiment task to the industry specialist."""
        return delegate(industry, task)

    cfg = get_llm_config(AGENT, default_tier="fast")
    return create_agent(
        lc.chat_model(cfg),
        tools=[ask_encyclopedia_researcher, ask_academic_researcher, ask_industry_analyst],
        system_prompt=("You are a research director. Split the request into tasks, delegate each to the right "
                       "specialist (call several in parallel when independent), then write an executive "
                       "briefing in markdown: summary, background, adoption, research frontier, sources."),
        middleware=lc.agent_middleware(cfg),
        name=AGENT,
    )


def run(prompt: str) -> str:
    result = build().invoke({"messages": [HumanMessage(prompt)]}, {"recursion_limit": 30})
    return lc.text(result["messages"][-1])
