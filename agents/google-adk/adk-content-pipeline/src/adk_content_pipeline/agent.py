"""ADK Content Pipeline - SequentialAgent researcher -> writer -> editor, passing state through ``output_key``.

Each agent's final answer is stored in session state under its ``output_key`` and injected into the next
agent's instruction with ``{key}`` templating.
"""

from __future__ import annotations

import asyncio

from google.adk.agents import LlmAgent, SequentialAgent

from agentkit import get_llm_config
from agentkit.adapters import adk
from agentkit.tools import get_wikipedia_page, safe_tools, search_wikipedia

AGENT = "adk-content-pipeline"
EXAMPLE = "The history of the Python programming language"


def build() -> SequentialAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    common = {"model": adk.model(cfg), "generate_content_config": adk.generate_content_config(cfg)}
    researcher = LlmAgent(
        name="researcher", **common, output_key="research_notes", tools=safe_tools(search_wikipedia, get_wikipedia_page),
        instruction=("Research the user's topic on Wikipedia (search, then read the 1-2 best pages). Output factual "
                     "bullet notes with dates and names, and the page URLs at the end."),
    )
    writer = LlmAgent(
        name="writer", **common, output_key="draft",
        instruction=("Write a ~500-word blog article from these research notes only. Engaging title, intro, 3-4 "
                     "sections with headings, conclusion.\n\nResearch notes:\n{research_notes}"),
    )
    editor = LlmAgent(
        name="editor", **common, output_key="final_article",
        instruction=("Edit the draft: fix factual inconsistencies against the notes, tighten wording, keep markdown, "
                     "and append a 'Sources' list with the URLs from the notes. Output only the final article.\n\n"
                     "Notes:\n{research_notes}\n\nDraft:\n{draft}"),
    )
    return SequentialAgent(name="content_pipeline", sub_agents=[researcher, writer, editor])


async def arun(prompt: str) -> str:
    result = await adk.run_agent(build(), prompt, app_name=AGENT)
    return result.state.get("final_article") or result.text


def run(prompt: str) -> str:
    return asyncio.run(arun(prompt))
