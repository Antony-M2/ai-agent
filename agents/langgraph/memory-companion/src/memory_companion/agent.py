"""Long-Term Memory Assistant - remembers user facts across sessions.

* Long-term memory: ``SqliteStore`` namespace ``("memories", user_id)`` (survives restarts).
* Short-term memory: ``SqliteSaver`` checkpoints per conversation thread.

Graph::

    START -> recall -> respond -> remember -> END
"""

from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.sqlite import SqliteStore
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc

AGENT = "memory-companion"
EXAMPLE = "My name is Priya and I prefer vegetarian food. What should I cook tonight?"
DATA = Path(__file__).resolve().parents[2] / ".data"


class Memories(BaseModel):
    facts: list[str] = Field(default_factory=list,
                             description="New durable facts about the user (name, preferences, goals). Empty if none.")


class State(MessagesState):
    user_id: str
    recalled: list[str]


def recall(state: State, *, store: BaseStore) -> dict[str, Any]:
    query = str(state["messages"][-1].content)
    items = store.search(("memories", state["user_id"]), query=query, limit=20)
    return {"recalled": [item.value["fact"] for item in items]}


def respond(state: State) -> dict[str, Any]:
    memory = "\n".join(f"- {m}" for m in state.get("recalled", [])) or "- (nothing yet)"
    reply = lc.chat_model_resilient(get_llm_config(AGENT, default_tier="fast")).invoke([
        SystemMessage(f"You are a warm personal assistant. What you remember about the user:\n{memory}\n"
                      "Use it naturally; never invent memories."),
        *state["messages"],
    ])
    return {"messages": [reply]}


def remember(state: State, *, store: BaseStore) -> dict[str, Any]:
    user_msg = next(m for m in reversed(state["messages"]) if isinstance(m, HumanMessage))
    found = lc.structured_model(get_llm_config(AGENT, default_tier="lite"), Memories).invoke([
        SystemMessage("Extract durable personal facts the user stated about themselves. Skip anything already known: "
                      + "; ".join(state.get("recalled", []))),
        HumanMessage(str(user_msg.content)),
    ])
    for fact in found.facts:
        store.put(("memories", state["user_id"]), str(uuid.uuid4()), {"fact": fact})
    return {}


def build(checkpointer: Any = None, store: BaseStore | None = None) -> Any:
    graph = StateGraph(State)
    graph.add_node("recall", recall)
    graph.add_node("respond", respond)
    graph.add_node("remember", remember)
    graph.add_edge(START, "recall")
    graph.add_edge("recall", "respond")
    graph.add_edge("respond", "remember")
    graph.add_edge("remember", END)
    return graph.compile(checkpointer=checkpointer, store=store, name=AGENT)


def run(prompt: str, user_id: str = "default-user", thread_id: str | None = None) -> str:
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA / "memory.sqlite", check_same_thread=False, isolation_level=None)
    store = SqliteStore(conn)
    store.setup()
    saver = SqliteSaver(conn)
    graph = build(saver, store)
    config = {"configurable": {"thread_id": thread_id or str(uuid.uuid4())}}
    result = graph.invoke({"messages": [HumanMessage(prompt)], "user_id": user_id}, config)
    known = [i.value["fact"] for i in store.search(("memories", user_id), limit=50)]
    conn.close()
    return lc.text(result["messages"][-1]) + "\n\n_Memories stored for this user:_ " + "; ".join(known)
