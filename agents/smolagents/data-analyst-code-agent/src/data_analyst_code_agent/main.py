"""Command-line entry point: `uv run data-analyst-code-agent run "..."`."""

from agentkit.runtime import make_cli

from data_analyst_code_agent.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="CSV Data Analyst (Code Agent): Writes and runs pandas code in smolagents' sandboxed local executor to answer questions about a CSV.")

if __name__ == "__main__":
    app()
