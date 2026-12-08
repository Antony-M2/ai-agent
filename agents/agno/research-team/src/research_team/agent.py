"""Research Team - an Agno Team in coordinate mode: the leader delegates to researchers, then an editor."""

from __future__ import annotations

import re
from typing import Any

from agno.agent import Agent
from agno.team import Team, TeamMode

from agentkit import get_llm_config
from agentkit.adapters import agno as ag
from agentkit.tools import (
    get_wikipedia_page,
    safe_tools,
    search_arxiv,
    search_hackernews,
    search_openalex,
    search_wikipedia,
)

AGENT = "research-team"
EXAMPLE = "State of small language models in 2026"


def build() -> Team:
    cfg = get_llm_config(AGENT, default_tier="fast")
    web = Agent(name="Web Researcher", role="Finds background and industry discussion", **ag.agent_kwargs(cfg),
                tools=safe_tools(search_wikipedia, get_wikipedia_page, search_hackernews),
                instructions=["Use Wikipedia for background and Hacker News (sort_by_date) for recent industry "
                              "discussion. Return bullet facts with URLs."])
    academic = Agent(name="Academic Researcher", role="Finds recent papers", **ag.agent_kwargs(cfg),
                     tools=safe_tools(search_arxiv, search_openalex),
                     instructions=["Find 4-6 relevant recent papers (arXiv, OpenAlex from_year). Return title, "
                                   "year, one-line finding and URL for each."])
    editor = Agent(name="Editor", role="Turns research notes into a polished report", **ag.agent_kwargs(cfg),
                   instructions=["Write a structured markdown report from the notes you are given: summary, key "
                                 "trends, notable work, open questions, sources. Keep every URL."])
    return Team(
        name="Research Team", members=[web, academic, editor], mode=TeamMode.coordinate, **ag.agent_kwargs(cfg),
        markdown=True, add_datetime_to_context=True, max_iterations=6, share_member_interactions=True,
        instructions=["Delegate background/industry research to the Web Researcher and paper search to the Academic "
                      "Researcher, then pass BOTH sets of notes to the Editor verbatim (including every URL) and return the "
                      "Editor's report."],
    )


URL = re.compile(r"https?://[^\s)\]\"'>,]+")


def collect_urls(result: Any) -> list[str]:
    """URLs the members actually retrieved (tool results and notes), in first-seen order."""
    seen: dict[str, None] = {}
    for member in result.member_responses or []:
        texts = [str(t.result) for t in (member.tools or []) if t.result] + [str(member.content or "")]
        for text in texts:
            for url in URL.findall(text):
                seen.setdefault(url.rstrip(".;"), None)
    return list(seen)


def run(prompt: str) -> str:
    result = build().run(prompt)
    report = result.content or ""
    if "http" not in report and (urls := collect_urls(result)):
        report += "\n\n## Sources\n" + "\n".join(f"- {u}" for u in urls[:20])
    return report
