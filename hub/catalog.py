from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Stack:
    key: str
    name: str
    python: str
    url: str
    deps: list[str]


@dataclass(frozen=True)
class Agent:
    number: int
    slug: str
    stack: Stack
    title: str
    tier: str
    summary: str
    use_case: str
    pattern: str
    apis: list[str]
    example: str
    extra_deps: list[str] = field(default_factory=list)
    extra_scripts: dict[str, str] = field(default_factory=dict)
    verified: str = ""  # how / when the agent was last run end-to-end against a live LLM

    @property
    def package(self) -> str:
        return self.slug.replace("-", "_")

    @property
    def path(self) -> Path:
        return ROOT / "agents" / self.stack.key / self.slug

    @property
    def rel_path(self) -> str:
        return f"agents/{self.stack.key}/{self.slug}"

    @property
    def deps(self) -> list[str]:
        return [*self.stack.deps, *self.extra_deps]


def load() -> tuple[dict[str, Stack], list[Agent]]:
    data = tomllib.loads((ROOT / "catalog.toml").read_text(encoding="utf-8"))
    stacks = {k: Stack(key=k, **v) for k, v in data["stacks"].items()}
    agents = []
    for i, raw in enumerate(data["agents"], start=1):
        raw = dict(raw)
        raw["stack"] = stacks[raw["stack"]]
        agents.append(Agent(number=i, **raw))
    return stacks, agents


def select(agents: list[Agent], names: list[str] | None) -> list[Agent]:
    if not names:
        return agents
    wanted = set(names)
    chosen = [a for a in agents if a.slug in wanted or a.stack.key in wanted]
    unknown = wanted - {a.slug for a in chosen} - {a.stack.key for a in chosen}
    if unknown:
        raise SystemExit(f"Unknown agent/stack: {', '.join(sorted(unknown))}")
    return chosen
