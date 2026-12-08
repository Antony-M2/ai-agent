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


def launch_json(agents: list[Agent]) -> str:
    """``.vscode/launch.json``: debug any agent with its own .venv, plus agentkit, the MCP server and hub."""
    import json

    def python(folder: str) -> dict[str, object]:
        """Interpreter of a uv project folder (Linux/macOS and the dev container; Windows override)."""
        base = "${workspaceFolder}" + ("" if folder == "." else f"/{folder}")
        return {"python": f"{base}/.venv/bin/python", "windows": {"python": f"{base}/.venv/Scripts/python.exe"}}

    agent = "${input:agent}"
    common = {"type": "debugpy", "request": "launch", "console": "integratedTerminal", "justMyCode": True}
    run_agent = {**common, "program": "${workspaceFolder}/.vscode/run_agent.py", "cwd": f"${{workspaceFolder}}/{agent}",
                 **python(agent)}
    pytest_in = {**common, "module": "pytest", "cwd": f"${{workspaceFolder}}/{agent}", **python(agent)}
    agentkit = {**common, "cwd": "${workspaceFolder}/packages/agentkit", **python("packages/agentkit")}
    mcp_server = "agents/mcp/mcp-tools-server"
    configurations = [
        {"name": "Agent: run a prompt", **run_agent, "args": ["run", "${input:prompt}"]},
        {"name": "Agent: show its LLM settings", **run_agent, "args": ["config"]},
        {"name": "Agent: offline tests", **pytest_in, "args": ["-x", "--no-header", "-m", "not llm", "-k", "${input:testFilter}"]},
        {"name": "Agent: end-to-end LLM test", **pytest_in, "args": ["-x", "--no-header", "-m", "llm"]},
        {"name": "agentkit: command", **agentkit, "module": "agentkit.cli", "args": ["${input:agentkitCommand}"]},
        {"name": "agentkit: unit tests", **agentkit, "module": "pytest",
         "args": ["--no-header", "-m", "not live", "-k", "${input:testFilter}"]},
        {"name": "agentkit: live tool tests", **agentkit, "module": "pytest",
         "args": ["--no-header", "-m", "live", "-k", "${input:testFilter}"]},
        {"name": "MCP tools server (HTTP, port 8765)", **common, "module": "mcp_tools_server.server",
         "cwd": f"${{workspaceFolder}}/{mcp_server}", **python(mcp_server), "args": ["--transport", "http"]},
        {"name": "hub: command", **common, "module": "hub.cli", "cwd": "${workspaceFolder}", **python("."),
         "args": ["${input:hubCommand}"]},
        {"name": "Python: current file", **common, "program": "${file}", "cwd": "${fileDirname}"},
    ]
    inputs = [
        {"id": "agent", "type": "pickString", "description": "Agent to debug (runs with its own .venv: `uv run hub sync <agent>` first)",
         "options": [{"label": f"{a.slug}  ({a.stack.name})", "value": f"agents/{a.stack.key}/{a.slug}"} for a in agents],
         "default": f"agents/{agents[0].stack.key}/{agents[0].slug}"},
        {"id": "prompt", "type": "promptString", "description": "Prompt for the agent (leave empty for its example)", "default": ""},
        {"id": "testFilter", "type": "promptString", "description": "pytest -k expression (leave empty for all tests)", "default": ""},
        {"id": "agentkitCommand", "type": "pickString", "description": "agentkit command",
         "options": ["config", "models", "doctor"], "default": "config"},
        {"id": "hubCommand", "type": "pickString", "description": "hub command (all agents)",
         "options": ["list", "docs", "scaffold"], "default": "list"},
    ]
    body = json.dumps({"version": "0.2.0", "configurations": configurations, "inputs": inputs}, indent=2, ensure_ascii=False)
    return ("// Generated by `uv run hub scaffold` from catalog.toml (see hub/templates.py). Do not edit by hand.\n"
            "// Pick a configuration in Run and Debug (Ctrl+Shift+D), then choose the agent when asked.\n" + body + "\n")
