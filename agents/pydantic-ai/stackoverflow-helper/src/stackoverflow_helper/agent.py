"""Stack Overflow Debugging Helper - searches Stack Exchange, reads answers and streams a fix."""

from __future__ import annotations

import sys

from pydantic_ai import Agent

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import get_stackoverflow_answer, safe_tools, search_stackoverflow

AGENT = "stackoverflow-helper"
EXAMPLE = "TypeError: object of type 'NoneType' has no len() in pandas apply"


def build() -> Agent[None, str]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You are a senior Python developer. Search Stack Overflow (try the exact error, then a shorter "
                      "generalised query, optionally with a tag), open the 1-2 best accepted/high-score answers, "
                      "then reply in markdown: root cause, minimal fixed code, and links to the answers used."),
        tools=safe_tools(search_stackoverflow, get_stackoverflow_answer),
    )


def run(prompt: str, stream: bool = True) -> str:
    agent = build()
    if not stream:
        return agent.run_sync(prompt).output
    result = agent.run_stream_sync(prompt)
    chunks: list[str] = []
    for delta in result.stream_text(delta=True):
        chunks.append(delta)
        if sys.stdout.isatty():
            print(delta, end="", flush=True)
    if sys.stdout.isatty():
        print()
    return "".join(chunks)
