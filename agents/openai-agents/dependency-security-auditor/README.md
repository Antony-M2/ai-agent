# 21. Dependency Security Auditor

> **Stack:** OpenAI Agents SDK · **Default tier:** `fast` · **Full documentation:** [docs/agents/dependency-security-auditor.md](../../../docs/agents/dependency-security-auditor.md)

Parses requirements.txt / pyproject.toml, checks each pin against OSV and PyPI and writes a remediation report.

```bash
cd agents/openai-agents/dependency-security-auditor
uv sync
uv run dependency-security-auditor run "requirements-sample.txt"
uv run dependency-security-auditor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
