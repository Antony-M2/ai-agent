"""English Vocabulary Tutor - real dictionary data + quiz, with conversation memory per session."""

from __future__ import annotations

import uuid
from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import define_word, safe_tools

AGENT = "language-tutor"
EXAMPLE = "Teach me the words 'ubiquitous' and 'ephemeral' and quiz me."
SYSTEM = """You are a patient, encouraging English vocabulary tutor for intermediate learners.
For every word: look it up with the dictionary tool (never invent definitions), give the pronunciation,
a simple definition, part of speech, 2 natural example sentences, 2 synonyms and a memory tip.
Finish with a short quiz (fill-in-the-blank + one 'use it in a sentence' task). When the learner answers,
grade kindly and explain mistakes."""


def build(checkpointer: Any = None) -> Any:
    cfg = get_llm_config(AGENT, default_tier="lite")
    return create_agent(lc.chat_model(cfg), tools=safe_tools(define_word), system_prompt=SYSTEM,
                        middleware=lc.agent_middleware(cfg), checkpointer=checkpointer, name=AGENT)


def run(prompt: str, thread_id: str | None = None, agent: Any = None) -> str:
    agent = agent or build(InMemorySaver())
    config = {"configurable": {"thread_id": thread_id or str(uuid.uuid4())}, "recursion_limit": 20}
    result = agent.invoke({"messages": [HumanMessage(prompt)]}, config)
    return lc.text(result["messages"][-1])
