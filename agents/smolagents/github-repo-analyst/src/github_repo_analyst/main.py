"""Command-line entry point: `uv run github-repo-analyst run "..."`."""

from agentkit.runtime import make_cli

from github_repo_analyst.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="GitHub Repository Analyst: Analyses a repository's health: activity, releases, open PRs, README - and writes an assessment.")

if __name__ == "__main__":
    app()
