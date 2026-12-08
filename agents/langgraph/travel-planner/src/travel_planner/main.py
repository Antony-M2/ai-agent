"""Command-line entry point: `uv run travel-planner run "..."`."""

from agentkit.runtime import make_cli

from travel_planner.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Travel Planner: Builds a day-by-day itinerary using live weather, public holidays, country facts and currency rates.")

if __name__ == "__main__":
    app()
