"""Dependency Security Auditor - OSV + PyPI checks with a typed audit report (output_type)."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from agents import Agent, Runner, function_tool
from pydantic import BaseModel

from agentkit import get_llm_config
from agentkit.adapters import openai_agents as oa
from agentkit.tools import check_vulnerabilities, get_pypi_package, parse_requirements, safe

AGENT = "dependency-security-auditor"
SAMPLE = Path(__file__).parent / "requirements-sample.txt"
EXAMPLE = "requirements-sample.txt"


class Finding(BaseModel):
    package: str
    current_version: str
    latest_version: str
    vulnerability_ids: list[str]
    worst_severity: Literal["critical", "high", "moderate", "low", "none", "unknown"]
    minimum_safe_version: str
    action: str


class AuditReport(BaseModel):
    summary: str
    risk_level: Literal["critical", "high", "medium", "low"]
    findings: list[Finding]
    upgrade_command: str


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        name="Security auditor",
        instructions=("Audit every pinned dependency: call check_vulnerabilities for each package/version and "
                      "get_pypi_package for the latest release. Recommend the smallest upgrade that fixes all "
                      "known vulnerabilities (prefer the latest when no fixed version is listed). "
                      "Upgrade command uses: uv add 'pkg==version' ..."),
        tools=[function_tool(safe(check_vulnerabilities)), function_tool(safe(get_pypi_package))],
        output_type=AuditReport, model=oa.model(cfg), model_settings=oa.model_settings(cfg),
    )


def run(prompt: str) -> AuditReport:
    path = SAMPLE if prompt.strip() in ("", EXAMPLE) else Path(prompt.strip())
    pins = [r for r in parse_requirements(path.read_text()) if r["version"]]
    listing = "\n".join(f"- {r['name']} {r['operator']} {r['version']}" for r in pins)
    return Runner.run_sync(build(), f"Dependencies (PyPI):\n{listing}", max_turns=30).final_output
