"""Tech News Digest - ``create_agent`` with Hacker News tools that writes a categorised digest."""

from __future__ import annotations

from datetime import date
from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import fetch_url, safe_tools, search_hackernews, top_hackernews_stories

AGENT = "news-digest"
EXAMPLE = "AI agents and developer tools"
SYSTEM = f"""You are a tech newsletter editor. Today is {date.today():%d %B %Y}.
1. Fetch the current Hacker News front page.
2. Search Hacker News (newest first) for each topic the reader cares about.
3. Optionally open 1-2 of the most important article URLs to summarise them accurately.
Write a markdown digest: '## Top stories', one '## <topic>' section per interest, each item as
'- **[title](url)** - one-sentence why-it-matters (points, comments)'. Skip duplicates and ads."""


def build() -> Any:
    cfg = get_llm_config(AGENT, default_tier="lite")
    return create_agent(lc.chat_model(cfg), tools=safe_tools(top_hackernews_stories, search_hackernews, fetch_url),
                        system_prompt=SYSTEM, middleware=lc.agent_middleware(cfg), name=AGENT)


def run(prompt: str) -> str:
    result = build().invoke({"messages": [HumanMessage(f"My interests: {prompt}")]}, {"recursion_limit": 30})
    return lc.text(result["messages"][-1])
