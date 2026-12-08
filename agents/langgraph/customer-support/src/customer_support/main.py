"""Command-line entry point: `uv run customer-support run "..."`."""

from agentkit.runtime import make_cli

from customer_support.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Customer Support Agent: Routes tickets (order status / policy question / escalation), looks up orders in SQLite, answers from the policy KB and asks a human before refunds.")

if __name__ == "__main__":
    app()
