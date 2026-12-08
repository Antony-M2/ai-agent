# 38. Math Problem Solver

> **Stack:** smolagents (Hugging Face) · **Default tier:** `fast` · **Full documentation:** [docs/agents/math-solver.md](../../../docs/agents/math-solver.md)

Solves algebra / calculus / statistics problems by writing SymPy code and verifying the result.

```bash
cd agents/smolagents/math-solver
uv sync
uv run math-solver run "Find the derivative of x^3*sin(x), and solve x^2 - 5x + 6 = 0."
uv run math-solver config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
