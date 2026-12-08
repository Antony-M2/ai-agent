"""Command-line entry point: `uv run country-analyst run "..."`."""

from agentkit.runtime import make_cli
from country_analyst.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Country Economic Briefing: Combines country facts (open countries dataset) with World Bank indicators into a typed economic briefing.")

if __name__ == "__main__":
    app()
