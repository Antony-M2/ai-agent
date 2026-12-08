"""Command-line entry point: `uv run mcp-tools-server run "..."`."""

from agentkit.runtime import make_cli

from mcp_tools_server.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="MCP Real-World Tools Server: A FastMCP server exposing weather, Wikipedia, FX, arXiv and vulnerability tools over stdio or HTTP for any MCP client (Claude, Cursor, VS Code).")

if __name__ == "__main__":
    app()
