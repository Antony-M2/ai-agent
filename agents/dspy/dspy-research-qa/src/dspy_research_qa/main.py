"""Command-line entry point: `uv run dspy-research-qa run "..."`."""

from agentkit.runtime import make_cli

from dspy_research_qa.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="DSPy ReAct Research Q&A: A DSPy ReAct program grounded in Wikipedia, with a small evaluation set and metric.")

if __name__ == "__main__":
    app()
