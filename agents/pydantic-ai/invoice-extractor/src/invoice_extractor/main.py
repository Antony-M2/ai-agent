"""Command-line entry point: `uv run invoice-extractor run "..."`."""

from agentkit.runtime import make_cli

from invoice_extractor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Invoice Data Extractor: Extracts typed invoice fields and line items from PDF or text invoices and validates totals.")

if __name__ == "__main__":
    app()
