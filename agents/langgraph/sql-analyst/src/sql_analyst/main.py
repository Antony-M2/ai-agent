"""Command-line entry point: `uv run sql-analyst run "..."`."""

from agentkit.runtime import make_cli

from sql_analyst.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="SQL Data Analyst: Answers business questions by writing, executing and self-correcting SQL on a SQLite sales database.")

if __name__ == "__main__":
    app()
