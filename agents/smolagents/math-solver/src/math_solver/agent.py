"""Math Problem Solver - a smolagents CodeAgent that writes SymPy code, runs it, and verifies the result."""

from __future__ import annotations

from smolagents import CodeAgent

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb

AGENT = "math-solver"
EXAMPLE = "Find the derivative of x^3*sin(x), and solve x^2 - 5x + 6 = 0."


def build() -> CodeAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return CodeAgent(
        tools=[], model=lb.smolagents_model(cfg), max_steps=6, verbosity_level=lb.smolagents_verbosity(),
        additional_authorized_imports=["sympy", "sympy.*", "math", "fractions", "statistics", "itertools"],
        name="math_solver",
        instructions=("Solve with SymPy, never by mental arithmetic. Verify each result in code (substitute roots "
                      "back, differentiate an integral, etc.). The final answer must be markdown: each result in "
                      "LaTeX ($...$) plus one line on how it was verified."),
    )


def run(prompt: str) -> str:
    return str(build().run(prompt))
