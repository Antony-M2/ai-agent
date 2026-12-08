"""Command-line entry point: `uv run finance-agent run "..."`."""

from agentkit.runtime import make_cli

from finance_agent.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Personal Finance Assistant: Answers money questions with live FX and crypto data; remembers the conversation in SQLite.")

if __name__ == "__main__":
    app()
