"""Start an agent's own CLI under the VS Code debugger (used by launch.json).

launch.json runs this file with the agent's interpreter (``<agent>/.venv/bin/python``) and the agent folder as
the working directory. It reads the agent's console script from its pyproject.toml (``"<pkg>.main:app"``) and
calls it, which is what ``uv run <agent> ...`` does, so breakpoints in agent.py and in agentkit both hit.

An empty prompt is dropped, so the agent runs its built-in example.
"""

from __future__ import annotations

import importlib
import sys
import tomllib
from pathlib import Path


def main() -> None:
    pyproject = Path.cwd() / "pyproject.toml"
    if not pyproject.is_file():
        sys.exit(f"No pyproject.toml in {Path.cwd()}: launch.json should set cwd to the agent's folder.")
    project = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]
    module, _, attr = project["scripts"][project["name"]].partition(":")
    sys.argv = [project["name"], *(arg for arg in sys.argv[1:] if arg.strip())]
    getattr(importlib.import_module(module), attr)()


if __name__ == "__main__":
    main()
