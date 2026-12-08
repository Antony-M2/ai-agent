"""Command-line entry point: `uv run paper-finder run "..."`."""

from agentkit.runtime import make_cli

from paper_finder.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Academic Paper Finder: Finds and ranks papers on a topic from OpenAlex and arXiv, returning a typed reading list.")

if __name__ == "__main__":
    app()
