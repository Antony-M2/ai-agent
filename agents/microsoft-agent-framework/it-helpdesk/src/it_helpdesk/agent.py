"""IT Helpdesk Agent - Microsoft Agent Framework Agent with SQLite ticket tools, Stack Overflow search and an
AgentSession for multi-turn conversations."""

from __future__ import annotations

import asyncio

from agent_framework import Agent, AgentSession

from agentkit import get_llm_config
from agentkit.adapters import maf
from agentkit.tools import get_stackoverflow_answer, safe_tools, search_stackoverflow
from it_helpdesk.tickets import create_ticket, get_ticket, search_tickets, update_ticket

AGENT = "it-helpdesk"
EXAMPLE = "My VPN keeps disconnecting every 10 minutes on Windows. Please open a ticket."


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        name="ITHelpdesk", **maf.agent_kwargs(cfg),
        tools=safe_tools(create_ticket, get_ticket, search_tickets, update_ticket, search_stackoverflow,
                         get_stackoverflow_answer),
        instructions=("You are a friendly IT helpdesk agent. For a new problem: check for a similar open ticket, "
                      "open a ticket with the right category and priority, search Stack Overflow / Super User for "
                      "known fixes, add the 2-3 most useful troubleshooting steps (with links) as a ticket note and "
                      "set status waiting_on_user. Always tell the user the ticket number and the steps to try. "
                      "For follow-ups, update the existing ticket instead of opening a new one."),
    )


async def chat(prompts: list[str]) -> list[str]:
    """Run several turns in one AgentSession (the agent remembers the earlier turns)."""
    agent = build()
    session: AgentSession = agent.create_session()
    return [(await agent.run(p, session=session)).text for p in prompts]


def run(prompt: str) -> str:
    return asyncio.run(chat([prompt]))[0]
