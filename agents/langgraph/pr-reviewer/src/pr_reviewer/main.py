"""Command-line entry point: `uv run pr-reviewer run "..."`."""

from agentkit.runtime import make_cli

from pr_reviewer.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="balanced", help_text="GitHub PR Reviewer: Fetches a real pull request diff from GitHub and produces a structured code review (bugs, risks, suggestions).")

if __name__ == "__main__":
    app()
