"""Command-line entry point: `uv run investment-research-crew run "..."`."""

from agentkit.runtime import make_cli

from investment_research_crew.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Crypto & FX Investment Research Crew: Market data analyst and risk analyst crews produce a non-advisory market snapshot report.")

if __name__ == "__main__":
    app()
