# 48. MCP Real-World Tools Server

> **Stack:** MCP (FastMCP) · **Default tier:** `fast` · **Full documentation:** [docs/agents/mcp-tools-server.md](../../../docs/agents/mcp-tools-server.md)

A FastMCP server exposing weather, Wikipedia, FX, arXiv and vulnerability tools over stdio or HTTP for any MCP client (Claude, Cursor, VS Code).

```bash
cd agents/mcp/mcp-tools-server
uv sync
uv run mcp-tools-server run "selftest"
uv run mcp-tools-server config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
