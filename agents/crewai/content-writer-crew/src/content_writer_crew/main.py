"""Command-line entry point: `uv run content-writer-crew run "..."`."""

from agentkit.runtime import make_cli

from content_writer_crew.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="SEO Content Writer Crew: Topic researcher, outline strategist and writer create an SEO blog post grounded in sources.")

if __name__ == "__main__":
    app()
