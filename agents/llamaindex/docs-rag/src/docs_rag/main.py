"""Command-line entry point: `uv run docs-rag run "..."`."""

from agentkit.runtime import make_cli

from docs_rag.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Docs RAG Q&A: Indexes a folder of markdown docs with Gemini embeddings (persisted to disk) and answers with citations.")

if __name__ == "__main__":
    app()
