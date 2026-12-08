"""Command-line entry point: `uv run research-assistant run "..."`."""

from agentkit.runtime import make_cli

from research_assistant.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Research Assistant: Plans sub-questions, researches them on Wikipedia and arXiv, then writes a cited report.")

if __name__ == "__main__":
    app()
