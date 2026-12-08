"""Command-line entry point: `uv run crypto-analyst run "..."`."""

from agentkit.runtime import make_cli

from crypto_analyst.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Crypto Market Analyst (Guardrails): Answers crypto market questions with live data; an input guardrail blocks requests to execute trades.")

if __name__ == "__main__":
    app()
