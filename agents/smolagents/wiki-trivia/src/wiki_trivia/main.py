"""Command-line entry point: `uv run wiki-trivia run "..."`."""

from agentkit.runtime import make_cli

from wiki_trivia.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Wikipedia Fact Finder: A tool-calling agent that answers factual questions by searching and reading Wikipedia.")

if __name__ == "__main__":
    app()
