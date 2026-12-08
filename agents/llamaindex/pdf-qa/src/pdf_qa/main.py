"""Command-line entry point: `uv run pdf-qa run "..."`."""

from agentkit.runtime import make_cli

from pdf_qa.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="PDF Question Answering: Loads PDFs, chunks them with sentence splitting, and answers questions with page citations.")

if __name__ == "__main__":
    app()
