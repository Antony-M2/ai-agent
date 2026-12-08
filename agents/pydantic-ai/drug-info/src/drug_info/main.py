"""Command-line entry point: `uv run drug-info run "..."`."""

from agentkit.runtime import make_cli

from drug_info.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Drug Information Assistant: Summarises FDA label sections and reported adverse reactions for a medicine, with safety disclaimer.")

if __name__ == "__main__":
    app()
