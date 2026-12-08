"""Command-line entry point: `uv run finance-function-agent run "..."`."""

from agentkit.runtime import make_cli

from finance_function_agent.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="FX & Macro Function Agent: A LlamaIndex FunctionAgent that converts currencies, pulls historical FX and macro indicators.")

if __name__ == "__main__":
    app()
