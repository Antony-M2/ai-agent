"""Command-line entry point: `uv run web-extractor run "..."`."""

from agentkit.runtime import make_cli

from web_extractor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Structured Web Extractor: Fetches any web page and extracts a typed JSON record (entity, facts, dates, links) with structured output.")

if __name__ == "__main__":
    app()
