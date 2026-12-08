# 17. Crypto & FX Investment Research Crew

> **Stack:** CrewAI · **Default tier:** `fast` · **Full documentation:** [docs/agents/investment-research-crew.md](../../../docs/agents/investment-research-crew.md)

Market data analyst and risk analyst crews produce a non-advisory market snapshot report.

```bash
cd agents/crewai/investment-research-crew
uv sync
uv run investment-research-crew run "bitcoin, ethereum, solana in EUR"
uv run investment-research-crew config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
