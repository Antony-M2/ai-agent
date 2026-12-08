"""Weather Briefing with Memory - Agno agentic user memories in SQLite: tell it your city once, it remembers.

Run twice to see memory across sessions::

    uv run weather-briefing run "I live in Chennai. Should I carry an umbrella tomorrow?"
    uv run weather-briefing run "What's the weather going to be like this weekend?"
"""

from __future__ import annotations

import uuid
from pathlib import Path

from agno.agent import Agent
from agno.db.sqlite import SqliteDb

from agentkit import env, get_llm_config
from agentkit.adapters import agno as ag
from agentkit.tools import current_time, get_weather_for_place, safe_tools

AGENT = "weather-briefing"
EXAMPLE = "I live in Chennai. Should I carry an umbrella tomorrow?"
DB = Path(__file__).resolve().parents[2] / ".data" / "agno.db"


def user_id() -> str:
    return env("WEATHER_USER_ID", "default-user")


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="lite")
    DB.parent.mkdir(parents=True, exist_ok=True)
    return Agent(
        name="Weather Briefer", **ag.agent_kwargs(cfg), tools=safe_tools(get_weather_for_place, current_time),
        db=SqliteDb(db_file=str(DB)), enable_agentic_memory=True, add_memories_to_context=True,
        add_datetime_to_context=True, markdown=True,
        instructions=["Give short, practical weather briefings (what to wear/carry) from Open-Meteo forecasts.",
                      "If the user tells you where they live or their preferences, save it as a memory.",
                      "If they don't name a place, use the home city from memory; ask only if none is known."],
    )


def memories() -> list[str]:
    return [m.memory for m in build().get_user_memories(user_id=user_id()) or []]


def run(prompt: str) -> str:
    return build().run(prompt, user_id=user_id(), session_id=str(uuid.uuid4())).content
