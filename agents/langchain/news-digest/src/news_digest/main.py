"""Command-line entry point: `uv run news-digest run "..."`."""

from agentkit.runtime import make_cli

from news_digest.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Tech News Digest: Collects today's Hacker News front page plus topic searches and writes a categorised digest.")

if __name__ == "__main__":
    app()
