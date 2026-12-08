"""Command-line entry point: `uv run language-tutor run "..."`."""

from agentkit.runtime import make_cli

from language_tutor.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="lite", help_text="English Vocabulary Tutor: Explains words with real dictionary data, builds example sentences and quizzes the learner.")

if __name__ == "__main__":
    app()
