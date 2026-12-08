"""Command-line entry point: `uv run recruiter-crew run "..."`."""

from agentkit.runtime import make_cli

from recruiter_crew.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Technical Recruiter Crew: Screens a candidate's GitHub presence against a job description and writes an interview plan.")

if __name__ == "__main__":
    app()
