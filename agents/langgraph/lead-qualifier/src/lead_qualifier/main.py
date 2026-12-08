"""Command-line entry point: `uv run lead-qualifier run "..."`."""

from agentkit.runtime import make_cli

from lead_qualifier.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="B2B Lead Qualifier: Researches a company (Wikipedia, GitHub org, Hacker News mentions) and scores it against an ideal customer profile.")

if __name__ == "__main__":
    app()
