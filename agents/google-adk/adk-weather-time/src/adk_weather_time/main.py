"""Command-line entry point: `uv run adk-weather-time run "..."`."""

from agentkit.runtime import make_cli

from adk_weather_time.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="ADK Weather & Time Agent: Google ADK's canonical agent: weather + local time for any city, with real APIs.")

if __name__ == "__main__":
    app()
