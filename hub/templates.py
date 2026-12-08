"""File templates for agent folders (regenerated from catalog.toml)."""

from __future__ import annotations

from hub.catalog import Agent

PYPROJECT = '''[project]
name = "{slug}"
version = "1.0.0"
description = "{summary}"
readme = "README.md"
requires-python = ">={python}"
dependencies = [
    "agentkit",
{deps}
]

[project.scripts]
{slug} = "{package}.main:app"
{extra_scripts}
[dependency-groups]
dev = ["pytest==9.2.0", "pytest-asyncio==1.5.0"]

[tool.uv.sources]
agentkit = {{ path = "../../../packages/agentkit", editable = true }}
{uv_settings}
[build-system]
requires = ["hatchling==1.33.0"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/{package}"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
filterwarnings = ["ignore::DeprecationWarning", "ignore::PendingDeprecationWarning"]
markers = [
    "live: calls a real public API over the network",
    "llm: calls the configured LLM provider (needs an API key)",
]
'''

# NLTK (bundled by LlamaIndex) refuses to open hard-linked files, and uv hard-links from its cache by default.
COPY_STACKS = {"llamaindex"}
UV_COPY = """
[tool.uv]
link-mode = "copy"
"""

README = '''# {number}. {title}

> **Stack:** {stack} · **Default tier:** `{tier}` · **Full documentation:** [docs/agents/{slug}.md](../../../docs/agents/{slug}.md)

{summary}

```bash
cd {rel_path}
uv sync
uv run {slug} run "{example}"
uv run {slug} config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
'''

MAIN = '''"""Command-line entry point: `uv run {slug} run "..."`."""

{imports}

app = make_cli(AGENT, run, EXAMPLE, default_tier="{tier}", help_text="{title}: {summary_escaped}")

if __name__ == "__main__":
    app()
'''

def _main_imports(package: str) -> str:
    """The two first-party imports of main.py, in the order ruff's isort expects."""
    return "\n".join(sorted(["from agentkit.runtime import make_cli", f"from {package}.agent import AGENT, EXAMPLE, run"]))


DUNDER_MAIN = '''from {package}.main import app

app()
'''

INIT = '''"""{title} - {summary_escaped}"""
'''

CONFTEST = '''import os

import pytest


@pytest.fixture
def dummy_key(monkeypatch):
    """Lets offline tests build model objects without a real key."""
    for name in ("GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "XAI_API_KEY"):
        if not os.environ.get(name):
            monkeypatch.setenv(name, "test-key")
'''

AGENT_STUB = '''"""{title}."""

from __future__ import annotations

AGENT = "{slug}"
EXAMPLE = "{example}"


def run(prompt: str) -> str:
    raise NotImplementedError
'''

TEST_STUB = '''import pytest

from {package}.agent import EXAMPLE, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
'''


def render(agent: Agent) -> dict[str, str]:
    esc = agent.summary.replace('"', "'")
    ctx = dict(
        slug=agent.slug, package=agent.package, title=agent.title, number=agent.number, tier=agent.tier,
        summary=esc, summary_escaped=esc, python=agent.stack.python, stack=agent.stack.name,
        rel_path=agent.rel_path, example=agent.example.replace('"', "'"),
        deps="\n".join(f'    "{d}",' for d in agent.deps),
        extra_scripts="".join(f'{name} = "{target}"\n' for name, target in agent.extra_scripts.items()),
    )
    return {
        "pyproject.toml": PYPROJECT.format(**ctx, uv_settings=UV_COPY if agent.stack.key in COPY_STACKS else ""),
        ".python-version": agent.stack.python + "\n",
        "README.md": README.format(**ctx),
        f"src/{agent.package}/__init__.py": INIT.format(**ctx),
        f"src/{agent.package}/main.py": MAIN.format(**ctx, imports=_main_imports(agent.package)),
        f"src/{agent.package}/__main__.py": DUNDER_MAIN.format(**ctx),
        "tests/conftest.py": CONFTEST,
    }


def stubs(agent: Agent) -> dict[str, str]:
    ctx = dict(slug=agent.slug, package=agent.package, title=agent.title, example=agent.example.replace('"', "'"))
    return {f"src/{agent.package}/agent.py": AGENT_STUB.format(**ctx), "tests/test_agent.py": TEST_STUB.format(**ctx)}
