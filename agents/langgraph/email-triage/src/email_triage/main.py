"""Command-line entry point: `uv run email-triage run "..."`."""

from agentkit.runtime import make_cli

from email_triage.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="Inbox Triage & Reply Drafter: Classifies every email in a mailbox (.eml files), extracts action items and drafts replies, persisting state in SQLite.")

if __name__ == "__main__":
    app()
