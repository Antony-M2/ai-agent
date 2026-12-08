"""GitHub Repository Analyst - ToolCallingAgent with a planning step every 3 actions.

Set ``GITHUB_TOKEN`` for higher GitHub API rate limits (60 requests/hour without it).
"""

from __future__ import annotations

from smolagents import ToolCallingAgent

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import get_github_file, get_github_repo, list_github_pull_requests, list_github_releases

AGENT = "github-repo-analyst"
EXAMPLE = "Antony-M2/ai-agent"


def build() -> ToolCallingAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return ToolCallingAgent(
        tools=lb.smolagents_tools(get_github_repo, list_github_releases, list_github_pull_requests, get_github_file),
        model=lb.smolagents_model(cfg), planning_interval=3, max_steps=10, verbosity_level=lb.smolagents_verbosity(),
        name="repo_analyst",
        instructions=("You assess open-source repositories for due diligence. Gather: repo metadata, latest "
                      "releases, open and recently closed PRs, and the README (path README.md). Then write a "
                      "markdown report: overview, activity & maintenance, community, documentation quality, risks, "
                      "and a 1-10 health score with justification. Cite the numbers you found."),
    )


def run(prompt: str) -> str:
    return str(build().run(f"Analyse the GitHub repository {prompt.strip()}"))
