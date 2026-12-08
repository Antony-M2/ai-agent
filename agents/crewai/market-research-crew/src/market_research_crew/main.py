"""Command-line entry point: `uv run market-research-crew run "..."`."""

from agentkit.runtime import make_cli

from market_research_crew.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Market Research Crew: Researcher, analyst and writer agents produce a market report using World Bank data, Wikipedia and HN.")

if __name__ == "__main__":
    app()
