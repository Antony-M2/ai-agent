"""Command-line entry point: `uv run memory-companion run "..."`."""

from agentkit.runtime import make_cli

from memory_companion.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Long-Term Memory Assistant: A chat assistant that remembers user facts across sessions using a LangGraph store and SQLite checkpoints.")

if __name__ == "__main__":
    app()
