"""CSV Data Analyst - a smolagents CodeAgent that writes and runs pandas code against a DataFrame.

The CSV (``DATA_ANALYST_CSV`` or a generated sample) is loaded once and passed to the agent as the variable
``df`` via ``additional_args``; the agent can only import pandas / numpy / a few stdlib modules.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from smolagents import CodeAgent

from agentkit import env, get_llm_config
from agentkit.adapters import litellm_based as lb
from data_analyst_code_agent.sample import build_sample

AGENT = "data-analyst-code-agent"
EXAMPLE = "Which region has the highest average order value, and what is the month-over-month trend?"
SAMPLE = Path(__file__).resolve().parents[2] / ".data" / "orders.csv"


def load_frame() -> pd.DataFrame:
    path = Path(env("DATA_ANALYST_CSV") or (SAMPLE if SAMPLE.exists() else build_sample(SAMPLE)))
    return pd.read_csv(path)


def build() -> CodeAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return CodeAgent(
        tools=[], model=lb.smolagents_model(cfg), max_steps=8, verbosity_level=lb.smolagents_verbosity(),
        additional_authorized_imports=["pandas", "pandas.*", "numpy", "numpy.*", "math", "statistics", "datetime"],
        name="data_analyst",
        instructions=("You are a data analyst. A pandas DataFrame `df` is already loaded. Inspect columns/dtypes "
                      "first, then compute answers with pandas. Final answer: markdown with the key numbers, a "
                      "small table where useful, and one-line insights. Never guess numbers."),
    )


def run(prompt: str) -> str:
    df = load_frame()
    schema = ", ".join(f"{c} ({t})" for c, t in df.dtypes.astype(str).items())
    return str(build().run(f"{prompt}\n\nDataFrame `df`: {len(df)} rows; columns: {schema}",
                           additional_args={"df": df}))
