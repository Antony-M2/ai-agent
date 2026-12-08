"""``uv run hub ...`` - manage all agents in the repository."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from hub import templates
from hub.catalog import ROOT, Agent, load, select

app = typer.Typer(help="Scaffold, sync, test, run and document the agents in catalog.toml.", no_args_is_help=True)
console = Console()
NAMES = typer.Argument(None, help="Agent slugs or stack keys (default: all).")


def _env() -> dict[str, str]:
    env = dict(os.environ)
    env.pop("VIRTUAL_ENV", None)  # let uv pick each agent's own .venv
    return env


def _uv(agent: Agent, *args: str, timeout: int = 1800) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["uv", *args], cwd=agent.path, env=_env(), capture_output=True, text=True,
                          timeout=timeout, check=False)


@app.command("list")
def list_agents() -> None:
    """Table of all agents."""
    _, agents = load()
    table = Table("#", "agent", "stack", "tier", "python", "path")
    for a in agents:
        table.add_row(str(a.number), a.title, a.stack.name, a.tier, a.stack.python, a.rel_path)
    console.print(table)


@app.command()
def scaffold(names: list[str] = NAMES) -> None:
    """(Re)generate boilerplate files from catalog.toml; never overwrites agent.py / test_agent.py."""
    _, agents = load()
    for a in select(agents, names):
        for rel, content in templates.render(a).items():
            path = a.path / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        for rel, content in templates.stubs(a).items():
            path = a.path / rel
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
        console.print(f"scaffolded {a.rel_path}")
    launch = ROOT / ".vscode" / "launch.json"
    launch.parent.mkdir(exist_ok=True)
    launch.write_text(templates.launch_json(agents), encoding="utf-8")
    console.print(f"wrote {launch.relative_to(ROOT)}")


def _parallel(agents: list[Agent], fn, workers: int) -> list[tuple[Agent, bool, str, float]]:
    def job(a: Agent) -> tuple[Agent, bool, str, float]:
        start = time.perf_counter()
        ok, out = fn(a)
        return a, ok, out, time.perf_counter() - start

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(job, agents))
    return results


def _report(results: list[tuple[Agent, bool, str, float]], title: str) -> None:
    table = Table("#", "agent", "result", "time", title=title)
    for a, ok, _out, secs in results:
        table.add_row(str(a.number), a.slug, "[green]ok[/]" if ok else "[red]FAIL[/]", f"{secs:.0f}s")
    console.print(table)
    for a, ok, out, _ in results:
        if not ok:
            console.rule(f"[red]{a.slug}")
            console.print(out[-4000:])
    if not all(ok for _, ok, _, _ in results):
        raise typer.Exit(1)


@app.command()
def sync(names: list[str] = NAMES, workers: int = 4, upgrade: bool = False) -> None:
    """``uv sync --locked`` each agent's .venv from its uv.lock (``--upgrade`` re-resolves and rewrites the lock)."""
    _, agents = load()
    args = ["sync", "--all-groups"] + (["--upgrade"] if upgrade else ["--locked"])

    def fn(a: Agent) -> tuple[bool, str]:
        p = _uv(a, *args)
        return p.returncode == 0, p.stdout + p.stderr

    _report(_parallel(select(agents, names), fn, workers), "uv sync")


@app.command()
def lock(names: list[str] = NAMES, workers: int = 4) -> None:
    """``uv lock --check``-style refresh of every agent lockfile."""
    _, agents = load()

    def fn(a: Agent) -> tuple[bool, str]:
        p = _uv(a, "lock")
        return p.returncode == 0, p.stdout + p.stderr

    _report(_parallel(select(agents, names), fn, workers), "uv lock")


@app.command()
def test(
    names: list[str] = NAMES,
    llm: bool = typer.Option(False, "--llm", help="Also run the live end-to-end LLM test (uses your API key)."),
    workers: int = typer.Option(2, help="Agents tested in parallel (keep low on free-tier API keys)."),
) -> None:
    """Run each agent's pytest suite (offline + live API tests; add --llm for the end-to-end run)."""
    _, agents = load()
    marker = [] if llm else ["-m", "not llm"]

    def fn(a: Agent) -> tuple[bool, str]:
        p = _uv(a, "run", "--all-groups", "pytest", "-q", "-x", "--no-header", "-p", "no:cacheprovider", *marker)
        return p.returncode in (0, 5), p.stdout + p.stderr

    _report(_parallel(select(agents, names), fn, workers), "pytest" + (" (with live LLM)" if llm else ""))


@app.command()
def run(slug: str, prompt: str = typer.Argument(None, help="Prompt (default: the agent's example).")) -> None:
    """Run one agent: ``uv run hub run sql-analyst "top customers?"``."""
    _, agents = load()
    agent = select(agents, [slug])[0]
    cmd = ["uv", "run", agent.slug, "run"] + ([prompt] if prompt else [])
    raise typer.Exit(subprocess.call(cmd, cwd=agent.path, env=_env()))


@app.command()
def docs() -> None:
    """Regenerate docs/agents/*.md, docs/index.md and the README agents table."""
    from hub.docs import generate

    for path in generate():
        console.print(f"wrote {Path(path).relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(app())
