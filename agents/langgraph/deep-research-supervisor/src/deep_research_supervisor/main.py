"""Command-line entry point: `uv run deep-research-supervisor run "..."`."""

from agentkit.runtime import make_cli

from deep_research_supervisor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Deep Research (Supervisor Multi-Agent): A supervisor delegates to specialist sub-agents (encyclopedia, academic, tech-news) and merges their findings.")

if __name__ == "__main__":
    app()
