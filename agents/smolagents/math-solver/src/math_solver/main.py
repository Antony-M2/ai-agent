"""Command-line entry point: `uv run math-solver run "..."`."""

from agentkit.runtime import make_cli

from math_solver.agent import AGENT, EXAMPLE, run

app = make_cli(AGENT, run, EXAMPLE, default_tier="fast", help_text="Math Problem Solver: Solves algebra / calculus / statistics problems by writing SymPy code and verifying the result.")

if __name__ == "__main__":
    app()
