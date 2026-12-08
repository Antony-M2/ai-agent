"""Command-line entry point: `uv run adaptive-rag run "..."`."""

from agentkit.runtime import make_cli

from adaptive_rag.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Adaptive RAG over Docs: Embeds this repo's documentation with Gemini embeddings, grades retrieved chunks, rewrites the query and retries before answering with sources.")

if __name__ == "__main__":
    app()
