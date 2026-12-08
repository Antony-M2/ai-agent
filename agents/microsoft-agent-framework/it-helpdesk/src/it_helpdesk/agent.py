"""IT Helpdesk Agent."""

from __future__ import annotations

AGENT = "it-helpdesk"
EXAMPLE = "My VPN keeps disconnecting every 10 minutes on Windows. Please open a ticket."


def run(prompt: str) -> str:
    raise NotImplementedError
