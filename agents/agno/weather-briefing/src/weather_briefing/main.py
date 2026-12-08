"""Command-line entry point: `uv run weather-briefing run "..."`."""

from agentkit.runtime import make_cli

from weather_briefing.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Weather Briefing with Memory: Gives weather briefings and remembers the user's home city between sessions (Agno user memories).")

if __name__ == "__main__":
    app()
