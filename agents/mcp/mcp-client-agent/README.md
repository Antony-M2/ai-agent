# 49. MCP Client Agent

> **Stack:** MCP (FastMCP) · **Default tier:** `fast` · **Full documentation:** [docs/agents/mcp-client-agent.md](../../../docs/agents/mcp-client-agent.md)

A Pydantic AI agent that launches the MCP tools server over stdio and uses its tools.

```bash
cd agents/mcp/mcp-client-agent
uv sync
uv run mcp-client-agent run "What's the weather in Oslo and how much is 100 NOK in EUR?"
uv run mcp-client-agent config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
