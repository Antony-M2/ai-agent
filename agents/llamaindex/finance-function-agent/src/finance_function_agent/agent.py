"""FX & Macro Function Agent."""

from __future__ import annotations

AGENT = "finance-function-agent"
EXAMPLE = "How much is 2500 USD in INR today, and how did INR move vs USD over the last 30 days?"


def run(prompt: str) -> str:
    raise NotImplementedError
