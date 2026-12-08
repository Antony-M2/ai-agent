"""MCP Client Agent - a Pydantic AI agent that launches the mcp-tools-server over stdio and uses its tools.

The server runs in its own uv project/venv (``uv run --directory ../mcp-tools-server mcp-tools-server-serve``), so
this shows the real MCP boundary: tool discovery and calls go over JSON-RPC on stdin/stdout. Set
``MCP_SERVER_URL`` (e.g. http://127.0.0.1:8765/mcp) to use a server already running over HTTP instead.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset

from agentkit import env, get_llm_config
from agentkit.adapters import pydantic_ai as pai

AGENT = "mcp-client-agent"
EXAMPLE = "What's the weather in Oslo and how much is 100 NOK in EUR?"
SERVER_DIR = Path(__file__).resolve().parents[3] / "mcp-tools-server"


def toolset() -> MCPToolset:
    if url := env("MCP_SERVER_URL"):
        return MCPToolset(url)
    child_env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}  # let uv pick the server's venv
    transport = StdioTransport(command=shutil.which("uv") or "uv",
                               args=["run", "--quiet", "--directory", str(SERVER_DIR), "mcp-tools-server-serve"],
                               env=child_env)
    return MCPToolset(Client(transport, init_timeout=120, timeout=120))


def build() -> Agent[None, str]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), toolsets=[toolset()], model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You are a helpful assistant whose tools come from an MCP server. Use them for every fact "
                      "(weather, exchange rates, Wikipedia, papers, vulnerabilities) and mention which tool "
                      "provided each answer."),
    )


def run(prompt: str) -> str:
    return build().run_sync(prompt).output
