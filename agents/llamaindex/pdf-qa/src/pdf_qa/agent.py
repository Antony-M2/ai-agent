"""PDF Question Answering."""

from __future__ import annotations

AGENT = "pdf-qa"
EXAMPLE = "What is the refund window and who approves exceptions?"


def run(prompt: str) -> str:
    raise NotImplementedError
