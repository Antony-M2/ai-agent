"""Command-line entry point: `uv run dependency-upgrade-advisor run "..."`."""

from agentkit.runtime import make_cli

from dependency_upgrade_advisor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Dependency Upgrade Advisor: Compares pinned Python dependencies with the latest PyPI releases and release notes and plans safe upgrades.")

if __name__ == "__main__":
    app()
