"""Command-line entry point: `uv run adk-content-pipeline run "..."`."""

from adk_content_pipeline.agent import AGENT, EXAMPLE, run
from agentkit.runtime import make_cli

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="ADK Content Pipeline: SequentialAgent: researcher -> writer -> editor, passing state via output_key.")

if __name__ == "__main__":
    app()
