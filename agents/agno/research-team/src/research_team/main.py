"""Command-line entry point: `uv run research-team run "..."`."""

from agentkit.runtime import make_cli

from research_team.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Research Team (Agno Team): An Agno Team coordinating a web researcher, an academic researcher and an editor.")

if __name__ == "__main__":
    app()
