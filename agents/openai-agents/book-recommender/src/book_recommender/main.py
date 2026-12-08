"""Command-line entry point: `uv run book-recommender run "..."`."""

from agentkit.runtime import make_cli

from book_recommender.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, help_text="Book Recommender: Recommends books from Open Library based on the reader's taste, with reasons.")

if __name__ == "__main__":
    app()
