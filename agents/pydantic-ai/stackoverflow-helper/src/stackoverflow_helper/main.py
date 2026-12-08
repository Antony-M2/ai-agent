"""Command-line entry point: `uv run stackoverflow-helper run "..."`."""

from agentkit.runtime import make_cli

from stackoverflow_helper.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Stack Overflow Debugging Helper: Searches Stack Overflow for an error, reads accepted answers and proposes a fix with links.")

if __name__ == "__main__":
    app()
