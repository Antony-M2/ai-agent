"""Command-line entry point: `uv run mcp-client-agent run "..."`."""

from agentkit.runtime import make_cli

from mcp_client_agent.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="MCP Client Agent: A Pydantic AI agent that launches the MCP tools server over stdio and uses its tools.")

if __name__ == "__main__":
    app()
