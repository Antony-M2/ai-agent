"""Command-line entry point: `uv run travel-concierge-handoffs run "..."`."""

from agentkit.runtime import make_cli

from travel_concierge_handoffs.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Travel Concierge (Handoffs): A triage agent hands off to weather, currency and holiday specialists.")

if __name__ == "__main__":
    app()
