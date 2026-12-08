"""Customer Support Agent - router + tool-using support agent + human approval for refunds.

Graph::

    START -> classify --(escalate)--> handoff -> END
                     \\--(else)----> support_agent (create_agent: lookup_order, search_policy,
                                                     issue_refund[interrupt -> human]) -> END

State is checkpointed in SQLite, so an interrupted refund can be resumed later with the thread id.
"""

from __future__ import annotations

import sqlite3
import sys
import uuid
from typing import Any, Literal

from langchain.agents import create_agent
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from customer_support.store import DATA_DIR, get_order, record_refund, search_policies

AGENT = "customer-support"
EXAMPLE = "Hi, where is my order 1003? Also, can I return it if I don't like it?"
AUTO_APPROVE_LIMIT = 200.0


class Triage(BaseModel):
    intent: Literal["order_status", "returns_refunds", "product_question", "complaint", "other"]
    escalate: bool = Field(description="True only for legal threats, safety issues or abusive messages")
    sentiment: Literal["positive", "neutral", "negative"]


class State(MessagesState):
    triage: dict[str, Any]


@tool
def lookup_order(order_id: int) -> dict:
    """Look up an order's status, item, amount and tracking number by its numeric id."""
    return get_order(order_id) or {"error": f"Order {order_id} not found"}


@tool
def search_policy(question: str) -> list[str]:
    """Search the store policy knowledge base (shipping, returns, refunds, warranty, order changes)."""
    return search_policies(question)


@tool
def issue_refund(order_id: int, reason: str) -> str:
    """Issue a refund for an order. Refunds above 200 USD or older than 30 days need human approval."""
    order = get_order(order_id)
    if not order:
        return f"Order {order_id} not found"
    if order["status"] not in ("delivered", "shipped"):
        return f"Order {order_id} is '{order['status']}' and cannot be refunded"
    approver = "auto"
    if order["amount"] > AUTO_APPROVE_LIMIT or order["status"] == "delivered":
        decision = interrupt({"action": "approve_refund", "order": order, "reason": reason})
        if not (isinstance(decision, dict) and decision.get("approved")):
            return "A supervisor declined the refund. Apologise and offer a return label instead."
        approver = decision.get("by", "supervisor")
    record_refund(order_id, order["amount"], reason, approver)
    return f"Refund of {order['amount']} USD for order {order_id} recorded (approved by {approver})."


def _cfg():
    return get_llm_config(AGENT, default_tier="fast")


def classify(state: State) -> dict[str, Any]:
    last = state["messages"][-1].content
    triage = lc.structured_model(_cfg(), Triage).invoke([
        SystemMessage("Classify this customer support message."), HumanMessage(str(last))])
    return {"triage": triage.model_dump()}


def after_classify(state: State) -> Literal["handoff", "support_agent"]:
    return "handoff" if state["triage"]["escalate"] else "support_agent"


def handoff(state: State) -> dict[str, list[AnyMessage]]:
    return {"messages": [SystemMessage("Escalated to a human agent (priority queue). A specialist will reply "
                                       "within 1 business hour.")]}


def build(checkpointer: Any = None) -> Any:
    cfg = _cfg()
    support_agent = create_agent(
        lc.chat_model(cfg),
        tools=[lookup_order, search_policy, issue_refund],
        system_prompt=("You are a friendly, concise customer support agent for an online store. Always look up "
                       "orders and policies with the tools instead of guessing. Quote policy facts precisely."),
        middleware=lc.agent_middleware(cfg),
        name="support_agent",
    )
    graph = StateGraph(State)
    graph.add_node("classify", classify)
    graph.add_node("handoff", handoff)
    graph.add_node("support_agent", support_agent)
    graph.add_edge(START, "classify")
    graph.add_conditional_edges("classify", after_classify)
    graph.add_edge("handoff", END)
    graph.add_edge("support_agent", END)
    return graph.compile(checkpointer=checkpointer, name=AGENT)


def _ask_human(payload: dict[str, Any]) -> dict[str, Any]:
    order = payload["order"]
    print(f"\n[approval needed] refund {order['amount']} USD for order {order['order_id']} - {payload['reason']}")
    if not sys.stdin.isatty():
        print("(non-interactive session: declining automatically)")
        return {"approved": False}
    answer = input("Approve? [y/N] ").strip().lower()
    return {"approved": answer == "y", "by": "cli-supervisor"}


def run(prompt: str, thread_id: str | None = None) -> str:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA_DIR / "checkpoints.sqlite", check_same_thread=False)
    graph = build(SqliteSaver(conn))
    config = {"configurable": {"thread_id": thread_id or str(uuid.uuid4())}}
    result = graph.invoke({"messages": [HumanMessage(prompt)]}, config)
    while result.get("__interrupt__"):
        decision = _ask_human(result["__interrupt__"][0].value)
        result = graph.invoke(Command(resume=decision), config)
    conn.close()
    triage = result.get("triage", {})
    return f"_triage: {triage}_\n\n" + lc.text(result["messages"][-1])
