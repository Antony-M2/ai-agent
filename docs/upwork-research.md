# Upwork demand research: agents vs. RAG, MCP and fine-tuning

**Question.** Are AI-agent jobs really in higher demand on Upwork than LLM fine-tuning, RAG and MCP work, and how is
demand moving?

**Answer.** Yes, by a wide margin. Agent jobs get roughly 5–6× more postings than RAG, about 15× more than MCP and
about 60× more than fine-tuning, and agent demand is rising.

## Method

Data was collected on 2026-12-08 through the Upwork connector's job search (live marketplace data on the
author's account).

- Upwork's search returns open jobs from roughly the **last 50–55 days**. It cannot reach back a full year and
  returns **no total counts**.
- Volume was estimated by **paging through results by offset** (newest first) until they ran out, which gives
  how many postings exist and how many days they span, and therefore **postings per day**.
- Matching was on **job titles**, the strictest signal that a job is *about* that topic rather than mentioning it.

## Results

| Jobs with these words in the title | Postings found | Days covered | ≈ per day | Relative to agents |
|---|---|---|---|---|
| "AI agent" (also matches "agentic") | 500+ | ~48 | **10+** | 1× |
| "RAG" | ~80–120 | ~52 | ~1.8 | ≈ 1/6 |
| "MCP" | ~31–45 | ~52 | ~0.7 | ≈ 1/15 |
| "fine-tuning" | ~5–9 | ~52 | ~0.15 | ≈ 1/60 |

A broader probe on titles containing just "agent" found about **1,000 postings in 34 days** (≈ 29 a day), against
about 80 for "RAG" in 52 days.

### Trend

- **Last 18 days:** about **14 agent jobs a day**, against about **8 a day** in the month before.
- Part of this rise is structural: closed jobs drop out of search, so older periods are under-counted. The
  direction agrees with Upwork's own figures below.

### Longer-term context (Upwork's published research)

Upwork's tools cannot show a year of history, so the year-over-year picture comes from Upwork's own reports:

- [In-Demand Skills 2026](https://upwork.com/research/in-demand-skills-2026): demand for AI skills more than
  doubled (**+109% year over year**); AI integration **+178%**; chatbot development **+71%**
  ([press release](https://investors.upwork.com/news-releases/news-release-details/upworks-demand-skills-2026-demand-top-ai-skills-more-doubles-ai)).

## What clients ask for

Agent job titles and descriptions cluster around: customer-support and sales agents, research and report
agents, workflow automation (email, CRM, calendars, tickets), document processing (invoices, PDFs), data-analysis
agents, voice and chat assistants, and integrations through MCP. These use cases shaped the 50 agents in this
repository (see the *Use case* line on each agent's page).

## Frameworks

The frameworks covered are the ones most often named in agent job posts and in 2026 framework surveys
([Workday](https://www.workday.com/en-us/perspectives/ai/2026/01/top-ai-agent-frameworks.html),
[JetBrains](https://blog.jetbrains.com/pycharm/2026/06/top-agentic-frameworks-for-building-applications-2026/)):

| Framework | Agents here | Typical asks |
|---|---|---|
| LangGraph / LangChain | 13 | Stateful workflows, human approval, memory, RAG |
| CrewAI | 5 | Role-based multi-agent "crews" |
| OpenAI Agents SDK | 5 | Handoffs, guardrails, sessions |
| Pydantic AI | 7 | Typed, validated outputs |
| LlamaIndex | 4 | RAG over documents |
| smolagents | 4 | Code-writing agents |
| Agno | 4 | Fast agents with memory and teams |
| Google ADK | 3 | Gemini-native multi-agent apps |
| Microsoft Agent Framework | 2 | Enterprise agents on Microsoft's stack |
| MCP (FastMCP) | 2 | Tool servers for Claude, Cursor, VS Code |
| DSPy | 1 | Optimisable LLM programs |

## Caveats

- A snapshot of open postings, not a census; repeated weekly sampling would give a cleaner trend.
- Title matching misses agent jobs with other titles ("AI automation engineer", "chatbot developer"), so agent
  demand is, if anything, under-counted.
- Counts within a band (for example "~80–120") reflect results that shifted while paging.
