"""Hybrid Search RAG (BM25 + Vectors)."""

from __future__ import annotations

AGENT = "hybrid-search-rag"
EXAMPLE = "Which programming language was created by Guido van Rossum and what is its typing discipline?"


def run(prompt: str) -> str:
    raise NotImplementedError
