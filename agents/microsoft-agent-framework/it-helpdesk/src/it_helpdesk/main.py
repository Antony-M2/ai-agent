"""Command-line entry point: `uv run it-helpdesk run "..."`."""

from agentkit.runtime import make_cli

from it_helpdesk.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="IT Helpdesk Agent: Creates, searches and updates IT tickets in SQLite and suggests fixes from Stack Overflow.")

if __name__ == "__main__":
    app()
