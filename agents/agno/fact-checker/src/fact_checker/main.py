"""Command-line entry point: `uv run fact-checker run "..."`."""

from agentkit.runtime import make_cli

from fact_checker.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Fact Checker: Breaks a claim into verifiable statements, checks each against Wikipedia and returns a typed verdict.")

if __name__ == "__main__":
    app()
