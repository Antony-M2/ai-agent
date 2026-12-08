"""Command-line entry point: `uv run hybrid-search-rag run "..."`."""

from agentkit.runtime import make_cli

from hybrid_search_rag.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Hybrid Search RAG (BM25 + Vectors): Fuses BM25 keyword retrieval with vector retrieval (reciprocal rank fusion) over Wikipedia articles.")

if __name__ == "__main__":
    app()
