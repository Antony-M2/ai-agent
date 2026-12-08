"""Research Assistant - plan sub-questions, research each in parallel, write a cited report.

Graph::

    START -> plan -> (Send x N) research -> write -> END
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import ToolError, get_wikipedia_page, search_arxiv, search_wikipedia

AGENT = "research-assistant"
EXAMPLE = "What are the main approaches to evaluating LLM agents?"


class Plan(BaseModel):
    sub_questions: list[str] = Field(description="2-4 focused, non-overlapping research questions", max_length=4)


class Finding(TypedDict):
    question: str
    notes: str
    sources: list[str]


class State(TypedDict):
    topic: str
    sub_questions: list[str]
    findings: Annotated[list[Finding], operator.add]
    report: str


class ResearchTask(TypedDict):
    question: str


def _model() -> Any:
    return lc.chat_model_resilient(get_llm_config(AGENT, default_tier="fast"))


def plan(state: State) -> dict[str, Any]:
    planner = lc.structured_model(get_llm_config(AGENT, default_tier="fast"), Plan)
    result = planner.invoke([
        SystemMessage("You are a research lead. Break the topic into 2-4 sub-questions that together cover it."),
        HumanMessage(state["topic"]),
    ])
    return {"sub_questions": result.sub_questions[:4] or [state["topic"]]}


def fan_out(state: State) -> list[Send]:
    return [Send("research", {"question": q}) for q in state["sub_questions"]]


def research(task: ResearchTask) -> dict[str, Any]:
    """Gather evidence for one sub-question from Wikipedia and arXiv, then take notes."""
    question = task["question"]
    evidence, sources = [], []
    try:
        hits = search_wikipedia(question, limit=2)
        for hit in hits[:2]:
            page = get_wikipedia_page(hit["title"], max_chars=2500)
            evidence.append(f"[Wikipedia: {page['title']}] {page['content']}")
            sources.append(page["url"])
    except ToolError as exc:
        evidence.append(f"(Wikipedia unavailable: {exc})")
    try:
        for paper in search_arxiv(question, max_results=3):
            evidence.append(f"[arXiv {paper['published']}: {paper['title']}] {paper['summary']}")
            sources.append(paper["url"])
    except ToolError as exc:
        evidence.append(f"(arXiv unavailable: {exc})")

    notes = _model().invoke([
        SystemMessage("Extract the facts relevant to the question from the evidence. Bullet points, cite the "
                      "source label in brackets after each fact. Say clearly if evidence is missing."),
        HumanMessage(f"Question: {question}\n\nEvidence:\n" + "\n\n".join(evidence)),
    ])
    return {"findings": [{"question": question, "notes": lc.text(notes), "sources": sources}]}


def write(state: State) -> dict[str, Any]:
    body = "\n\n".join(f"### {f['question']}\n{f['notes']}" for f in state["findings"])
    sources = sorted({s for f in state["findings"] for s in f["sources"]})
    report = _model().invoke([
        SystemMessage("Write a concise, well-structured markdown research report (title, key findings, "
                      "details per theme, open questions). Only use the notes provided; keep citations."),
        HumanMessage(f"Topic: {state['topic']}\n\nResearch notes:\n{body}"),
    ])
    text = lc.text(report)
    return {"report": text + "\n\n**Sources**\n" + "\n".join(f"- {s}" for s in sources)}


def build() -> Any:
    graph = StateGraph(State)
    graph.add_node("plan", plan)
    graph.add_node("research", research)
    graph.add_node("write", write)
    graph.add_edge(START, "plan")
    graph.add_conditional_edges("plan", fan_out, ["research"])
    graph.add_edge("research", "write")
    graph.add_edge("write", END)
    return graph.compile(name=AGENT)


def run(prompt: str) -> str:
    result = build().invoke({"topic": prompt, "findings": []})
    return result["report"]
