"""Command-line entry point: `uv run clinical-trials-finder run "..."`."""

from agentkit.runtime import make_cli

from clinical_trials_finder.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Clinical Trials Finder: Finds recruiting clinical trials for a condition and location and explains them in plain language.")

if __name__ == "__main__":
    app()
