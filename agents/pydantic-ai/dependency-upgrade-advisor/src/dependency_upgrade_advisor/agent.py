"""Dependency Upgrade Advisor - pinned requirements vs latest PyPI releases (+ GitHub release notes) -> UpgradePlan."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_ai import Agent

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import get_pypi_package, list_github_releases, parse_requirements, safe_tools

AGENT = "dependency-upgrade-advisor"
EXAMPLE = "requirements-sample.txt"
ROOT = Path(__file__).resolve().parents[2]


class Upgrade(BaseModel):
    package: str
    current: str
    latest: str
    bump: Literal["major", "minor", "patch", "none"]
    risk: Literal["low", "medium", "high"]
    notes: str = Field(description="Breaking changes / notable features or what to check")


class UpgradePlan(BaseModel):
    upgrades: list[Upgrade]
    order: list[str] = Field(description="Recommended upgrade order, lowest risk / foundational first")
    test_checklist: list[str]
    command: str = Field(description="uv add command with the new pins")


def bump_kind(current: str, latest: str) -> str:
    def parts(v: str) -> list[int]:
        return [int(p) if p.isdigit() else 0 for p in v.split(".")[:3]] + [0] * 3

    a, b = parts(current), parts(latest)
    if a[:3] == b[:3]:
        return "none"
    if a[0] != b[0] or (a[0] == 0 and a[1] != b[1]):  # 0.x minor bumps are breaking by convention
        return "major"
    return "minor" if a[1] != b[1] else "patch"


def build() -> Agent[None, UpgradePlan]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), output_type=UpgradePlan, model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You are a Python maintainer planning dependency upgrades. You get a table of pinned vs latest "
                      "versions from PyPI. For major/minor bumps, look up GitHub release notes (find the repo from "
                      "the PyPI homepage) and summarise breaking changes; if notes are unavailable, say what to "
                      "check. Rate risk and order upgrades sensibly (e.g. pydantic before fastapi)."),
        tools=safe_tools(get_pypi_package, list_github_releases),
    )


def version_table(text: str) -> str:
    rows = ["package | pinned | latest | bump | released | requires_python | homepage"]
    for req in parse_requirements(text):
        if not req["version"]:
            continue
        try:
            info = get_pypi_package(req["name"])
        except Exception as exc:  # noqa: BLE001 - report and continue
            rows.append(f"{req['name']} | {req['version']} | ? | ? | lookup failed: {exc} | |")
            continue
        rows.append(f"{req['name']} | {req['version']} | {info['latest_version']} | "
                    f"{bump_kind(req['version'], info['latest_version'])} | {info['released']} | "
                    f"{info['requires_python']} | {info['homepage']}")
    return "\n".join(rows)


def run(prompt: str) -> UpgradePlan:
    path = Path(prompt) if Path(prompt).is_file() else ROOT / prompt
    text = path.read_text(encoding="utf-8") if path.is_file() else prompt
    return build().run_sync("Current pins vs PyPI:\n" + version_table(text)).output
