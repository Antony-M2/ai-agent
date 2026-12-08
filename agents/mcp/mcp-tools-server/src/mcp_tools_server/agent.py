"""MCP Real-World Tools Server - ``run`` performs a protocol-level self-test; serve with ``mcp-tools-server-serve``.

This "agent" is the server side of MCP: it has no LLM of its own. Any MCP client (Claude, Cursor, VS Code or the
mcp-client-agent in this repo) brings the model and calls these tools.
"""

from __future__ import annotations

import asyncio
from typing import Any

from mcp_tools_server.server import mcp, selftest

AGENT = "mcp-tools-server"
EXAMPLE = "selftest"


def build() -> Any:
    return mcp


def run(prompt: str = EXAMPLE) -> dict[str, Any]:
    return asyncio.run(selftest())
