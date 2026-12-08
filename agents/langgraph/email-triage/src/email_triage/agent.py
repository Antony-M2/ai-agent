"""Inbox Triage & Reply Drafter.

Reads a folder of ``.eml`` files (the bundled sample inbox by default), classifies every message with
structured output, drafts replies where needed and stores results in SQLite plus ``.eml`` drafts.

Graph::

    START -> load --(Send per email)--> triage_email -> report -> END
"""

from __future__ import annotations

import json
import operator
import sqlite3
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc

AGENT = "email-triage"
EXAMPLE = "inbox"
SAMPLE_INBOX = Path(__file__).parent / "sample_inbox"
DATA = Path(__file__).resolve().parents[2] / ".data"


class Triage(BaseModel):
    category: Literal["sales_lead", "customer_support", "billing", "internal", "newsletter", "spam", "other"]
    priority: Literal["urgent", "high", "normal", "low"]
    summary: str = Field(description="One sentence")
    action_items: list[str] = Field(default_factory=list)
    needs_reply: bool
    deadline: str | None = Field(default=None, description="Deadline mentioned in the email, if any")


class State(TypedDict, total=False):
    folder: str
    results: Annotated[list[dict[str, Any]], operator.add]
    report: str


def parse_eml(path: Path) -> dict[str, str]:
    msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    body = msg.get_body(preferencelist=("plain", "html"))
    return {"file": path.name, "from": str(msg["From"]), "to": str(msg["To"]), "subject": str(msg["Subject"]),
            "date": str(msg["Date"]), "body": body.get_content() if body else ""}


def load(state: State) -> State:
    return {"results": []}


def fan_out(state: State) -> list[Send]:
    folder = Path(state.get("folder") or SAMPLE_INBOX)
    return [Send("triage_email", parse_eml(p)) for p in sorted(folder.glob("*.eml"))]


def triage_email(email: dict[str, str]) -> State:
    cfg = get_llm_config(AGENT, default_tier="lite")
    text = f"From: {email['from']}\nSubject: {email['subject']}\nDate: {email['date']}\n\n{email['body']}"
    triage = lc.structured_model(cfg, Triage).invoke([
        SystemMessage("You triage a company inbox. Newsletters/spam never need replies."), HumanMessage(text)])
    draft = None
    if triage.needs_reply:
        draft = lc.text(lc.chat_model_resilient(cfg).invoke([
            SystemMessage("Draft a short, professional reply on behalf of the Acme team. Do not invent prices, "
                          "dates or commitments - use [placeholders]. Sign as 'Acme Team'. Body only."),
            HumanMessage(text)]))
    return {"results": [{**email, **triage.model_dump(), "draft": draft}]}


def report(state: State) -> State:
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "drafts").mkdir(exist_ok=True)
    con = sqlite3.connect(DATA / "triage.db")
    con.execute("CREATE TABLE IF NOT EXISTS triage (file TEXT PRIMARY KEY, sender TEXT, subject TEXT, "
                "category TEXT, priority TEXT, summary TEXT, actions TEXT, draft TEXT)")
    order = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
    rows = sorted(state["results"], key=lambda r: order[r["priority"]])
    lines = ["| priority | category | from | subject | summary |", "|---|---|---|---|---|"]
    for r in rows:
        con.execute("INSERT OR REPLACE INTO triage VALUES (?,?,?,?,?,?,?,?)", (
            r["file"], r["from"], r["subject"], r["category"], r["priority"], r["summary"],
            json.dumps(r["action_items"]), r["draft"]))
        lines.append(f"| {r['priority']} | {r['category']} | {r['from'].split('<')[0].strip()} | "
                     f"{r['subject']} | {r['summary']} |")
        if r["draft"]:
            reply = EmailMessage()
            reply["To"], reply["Subject"] = r["from"], f"Re: {r['subject']}"
            reply.set_content(r["draft"])
            (DATA / "drafts" / r["file"]).write_bytes(bytes(reply))
    con.commit()
    con.close()
    actions = [f"- [{r['priority']}] {a} _(from {r['subject']})_" for r in rows for a in r["action_items"]]
    drafted = sum(1 for r in rows if r["draft"])
    return {"report": "\n".join(["## Inbox triage", *lines, "", "## Action items", *actions, "",
                                 f"{drafted} reply drafts saved to `{DATA / 'drafts'}`; results in `triage.db`."])}


def build() -> Any:
    graph = StateGraph(State)
    graph.add_node("load", load)
    graph.add_node("triage_email", triage_email)
    graph.add_node("report", report)
    graph.add_edge(START, "load")
    graph.add_conditional_edges("load", fan_out, ["triage_email"])
    graph.add_edge("triage_email", "report")
    graph.add_edge("report", END)
    return graph.compile(name=AGENT)


def run(prompt: str) -> str:
    folder = None if prompt.strip().lower() in ("", "inbox", "sample") else prompt.strip()
    return build().invoke({"folder": folder})["report"]
