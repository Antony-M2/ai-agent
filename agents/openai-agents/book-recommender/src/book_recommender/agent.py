"""Book Recommender - Open Library search + persistent session memory (SQLiteSession)."""

from __future__ import annotations

import uuid
from pathlib import Path

from agents import Agent, Runner, SQLiteSession, function_tool

from agentkit import get_llm_config
from agentkit.adapters import openai_agents as oa
from agentkit.tools import safe, search_books

AGENT = "book-recommender"
EXAMPLE = "I loved 'Sapiens' and 'Thinking, Fast and Slow'. What next?"
DATA = Path(__file__).resolve().parents[2] / ".data"


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="lite")
    return Agent(
        name="Librarian",
        instructions=("You are a well-read librarian. Infer the reader's taste, search Open Library for 4-6 "
                      "candidates (several searches by subject/author), and recommend 5 books that exist in the "
                      "results. For each: title, author, year, why it matches, and the Open Library link. "
                      "Remember earlier preferences in the conversation."),
        tools=[function_tool(safe(search_books))], model=oa.model(cfg), model_settings=oa.model_settings(cfg),
    )


def run(prompt: str, session_id: str | None = None) -> str:
    DATA.mkdir(parents=True, exist_ok=True)
    session = SQLiteSession(session_id or str(uuid.uuid4()), str(DATA / "sessions.db"))
    return Runner.run_sync(build(), prompt, session=session, max_turns=12).final_output
