"""Command-line entry point: `uv run dependency-security-auditor run "..."`."""

from agentkit.runtime import make_cli

from dependency_security_auditor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Dependency Security Auditor: Parses requirements.txt / pyproject.toml, checks each pin against OSV and PyPI and writes a remediation report.")

if __name__ == "__main__":
    app()
