"""GitHub PR Reviewer - map/reduce code review over a pull request (or a branch comparison).

Input: ``owner/repo#123`` (pull request) or ``owner/repo@base...head`` (compare two refs).

Graph::

    START -> fetch -> (Send per file) review_file -> summarize -> END
"""

from __future__ import annotations

import operator
import re
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import get_github_compare, get_github_pull_request

AGENT = "pr-reviewer"
EXAMPLE = "Antony-M2/ai-agent@main...ccr-ae32c4b0-g5bvqy"
MAX_FILES = 8
SKIP = re.compile(r"(\.lock|\.min\.js|\.svg|\.png|\.ipynb)$|(^|/)(uv\.lock|package-lock\.json)$")


class Issue(BaseModel):
    severity: Literal["blocker", "major", "minor", "nit"]
    line_hint: str = Field(description="Line or code snippet the comment refers to")
    comment: str


class FileReview(BaseModel):
    filename: str
    summary: str = Field(description="What changed in this file, one sentence")
    issues: list[Issue] = Field(default_factory=list)


class Verdict(BaseModel):
    decision: Literal["approve", "request_changes", "comment"]
    overview: str
    top_risks: list[str]


class State(TypedDict, total=False):
    target: str
    change: dict[str, Any]
    reviews: Annotated[list[dict[str, Any]], operator.add]
    report: str


def parse_target(target: str) -> tuple[str, str, str | None]:
    """Returns (repo, kind, ref): kind is 'pr' (ref=number) or 'compare' (ref='base...head')."""
    if m := re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", target.strip()):
        return m.group(1), "pr", m.group(2)
    if m := re.fullmatch(r"([\w.-]+/[\w.-]+)@([\w./-]+)\.\.\.([\w./-]+)", target.strip()):
        return m.group(1), "compare", f"{m.group(2)}...{m.group(3)}"
    raise ValueError("Use 'owner/repo#123' or 'owner/repo@base...head'")


def _cfg():
    return get_llm_config(AGENT, default_tier="balanced")


def fetch(state: State) -> State:
    repo, kind, ref = parse_target(state["target"])
    if kind == "pr":
        change = get_github_pull_request(repo, int(ref), max_patch_chars=40000)
    else:
        base, head = ref.split("...")
        change = get_github_compare(repo, base, head, max_patch_chars=40000)
        change["title"] = f"{base}...{head}"
    change["files"] = [f for f in change["files"] if f["patch"] and not SKIP.search(f["filename"])]
    return {"change": change, "reviews": []}


def fan_out(state: State) -> list[Send]:
    files = sorted(state["change"]["files"], key=lambda f: -(f["additions"] + f["deletions"]))[:MAX_FILES]
    context = state["change"].get("title", "")
    return [Send("review_file", {"file": f, "context": context}) for f in files] or [Send("summarize", state)]


def review_file(task: dict[str, Any]) -> State:
    f = task["file"]
    review = lc.structured_model(_cfg(), FileReview).invoke([
        SystemMessage("You are a meticulous senior engineer. Review this diff for bugs, security problems, "
                      "error handling, performance and readability. Only report real issues; no praise."),
        HumanMessage(f"Change: {task['context']}\nFile: {f['filename']} ({f['status']}, "
                     f"+{f['additions']}/-{f['deletions']})\n\n```diff\n{f['patch'][:12000]}\n```"),
    ])
    return {"reviews": [review.model_dump()]}


def summarize(state: State) -> State:
    reviews = state.get("reviews", [])
    verdict = lc.structured_model(_cfg(), Verdict).invoke([
        SystemMessage("Aggregate the per-file reviews into an overall verdict for the change."),
        HumanMessage(str(reviews) or "No reviewable files."),
    ])
    lines = [f"# Review: {state['change'].get('title', state['target'])}",
             f"**Decision:** `{verdict.decision}`\n\n{verdict.overview}", "## Top risks"]
    lines += [f"- {r}" for r in verdict.top_risks] or ["- none"]
    for r in reviews:
        lines.append(f"## `{r['filename']}`\n{r['summary']}")
        lines += [f"- **{i['severity']}** `{i['line_hint'][:80]}` - {i['comment']}" for i in r["issues"]]
    return {"report": "\n".join(lines)}


def build() -> Any:
    graph = StateGraph(State)
    graph.add_node("fetch", fetch)
    graph.add_node("review_file", review_file)
    graph.add_node("summarize", summarize)
    graph.add_edge(START, "fetch")
    graph.add_conditional_edges("fetch", fan_out, ["review_file", "summarize"])
    graph.add_edge("review_file", "summarize")
    graph.add_edge("summarize", END)
    return graph.compile(name=AGENT)


def run(prompt: str) -> str:
    return build().invoke({"target": prompt})["report"]
