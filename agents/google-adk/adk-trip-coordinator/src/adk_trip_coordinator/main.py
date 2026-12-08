"""Command-line entry point: `uv run adk-trip-coordinator run "..."`."""

from agentkit.runtime import make_cli

from adk_trip_coordinator.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="ADK Multi-Agent Trip Coordinator: A coordinator agent transfers to destination-research and logistics sub-agents.")

if __name__ == "__main__":
    app()
