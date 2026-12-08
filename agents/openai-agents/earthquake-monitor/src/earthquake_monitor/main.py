"""Command-line entry point: `uv run earthquake-monitor run "..."`."""

from agentkit.runtime import make_cli

from earthquake_monitor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Earthquake Monitor: Reports recent significant earthquakes globally or near a place, with tsunami flags.")

if __name__ == "__main__":
    app()
