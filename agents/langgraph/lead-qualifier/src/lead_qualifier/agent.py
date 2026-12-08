"""B2B Lead Qualifier - research a company, score it against an ICP, draft outreach.

Graph::

    START -> research -> score -> outreach -> END
"""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from agentkit import env, get_llm_config
from agentkit.adapters import langchain as lc
from agentkit.tools import get_github_user, get_wikipedia_page, safe, search_hackernews, search_wikipedia

AGENT = "lead-qualifier"
EXAMPLE = "Hugging Face"
DEFAULT_ICP = ("We sell an AI-agent observability platform. Ideal customers: software or AI-native companies, "
               "50-5000 employees, shipping LLM features in production, strong developer community, "
               "budget for developer tooling.")


class LeadScore(BaseModel):
    company: str
    fit_score: int = Field(ge=0, le=100)
    tier: Literal["A", "B", "C", "disqualified"]
    industry: str
    estimated_size: str
    buying_signals: list[str]
    risks: list[str]
    recommended_next_step: str


class State(TypedDict, total=False):
    company: str
    dossier: str
    score: dict[str, Any]
    email: str


def research(state: State) -> State:
    company = state["company"]
    parts = []
    hits = safe(search_wikipedia)(f"{company} company", 3)
    if isinstance(hits, list) and hits:
        page = safe(get_wikipedia_page)(hits[0]["title"], 3500)
        if isinstance(page, dict) and "content" in page:
            parts.append(f"## Wikipedia ({page['url']})\n{page['content']}")
    news = safe(search_hackernews)(company, 8, True)
    if isinstance(news, list):
        parts.append("## Recent Hacker News mentions\n" + "\n".join(
            f"- {n['created_at'][:10]} {n['title']} ({n['points']} pts)" for n in news))
    gh = safe(get_github_user)(company.replace(" ", "").lower())
    if isinstance(gh, dict) and "login" in gh:
        repos = ", ".join(f"{r['name']} ({r['stars']}*)" for r in gh["recent_repos"][:6])
        parts.append(f"## GitHub org {gh['login']}: {gh['public_repos']} public repos, "
                     f"{gh['followers']} followers. Recent: {repos}")
    return {"dossier": "\n\n".join(parts) or "No public information found."}


def score(state: State) -> State:
    cfg = get_llm_config(AGENT, default_tier="fast")
    icp = env("LEAD_ICP", DEFAULT_ICP)
    result = lc.structured_model(cfg, LeadScore).invoke([
        SystemMessage(f"You are a B2B sales researcher. Score the lead against this ICP:\n{icp}\n"
                      "Base every claim on the dossier; say 'unknown' rather than guessing."),
        HumanMessage(f"Company: {state['company']}\n\n{state['dossier']}"),
    ])
    return {"score": result.model_dump()}


def outreach(state: State) -> State:
    if state["score"]["tier"] == "disqualified":
        return {"email": "_Disqualified - no outreach drafted._"}
    cfg = get_llm_config(AGENT, default_tier="fast")
    email = lc.chat_model_resilient(cfg).invoke([
        SystemMessage("Write a 90-word personalised cold email referencing one concrete fact from the dossier. "
                      "Subject line first. No hype."),
        HumanMessage(f"Lead score: {state['score']}\n\nDossier:\n{state['dossier'][:3000]}"),
    ])
    return {"email": lc.text(email)}


def build() -> Any:
    graph = StateGraph(State)
    graph.add_node("research", research)
    graph.add_node("score", score)
    graph.add_node("outreach", outreach)
    graph.add_edge(START, "research")
    graph.add_edge("research", "score")
    graph.add_edge("score", "outreach")
    graph.add_edge("outreach", END)
    return graph.compile(name=AGENT)


def run(prompt: str) -> str:
    out = build().invoke({"company": prompt.strip()})
    s = out["score"]
    lines = [f"# Lead: {s['company']} - tier {s['tier']} ({s['fit_score']}/100)",
             f"**Industry:** {s['industry']} · **Size:** {s['estimated_size']}",
             "**Buying signals:**", *[f"- {x}" for x in s["buying_signals"]],
             "**Risks:**", *[f"- {x}" for x in s["risks"]],
             f"**Next step:** {s['recommended_next_step']}", "", "## Outreach draft", out["email"]]
    return "\n".join(lines)
