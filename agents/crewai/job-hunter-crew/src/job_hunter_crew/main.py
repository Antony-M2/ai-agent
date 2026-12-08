"""Command-line entry point: `uv run job-hunter-crew run "..."`."""

from agentkit.runtime import make_cli
from job_hunter_crew.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Job Hunter Crew: Finds live jobs (HN 'Who is hiring?' + Remotive) that match a candidate profile and writes tailored application notes.")

if __name__ == "__main__":
    app()
