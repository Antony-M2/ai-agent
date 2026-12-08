"""Helpers shared by the agents' command-line entry points."""

from __future__ import annotations

import asyncio
import logging
import os
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

console = Console()
T = TypeVar("T")


def setup_logging() -> None:
    level = os.environ.get("LOG_LEVEL", "WARNING").upper()
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    for noisy in ("httpx", "httpcore", "google_genai", "urllib3", "bm25s"):
        logging.getLogger(noisy).setLevel(max(logging.WARNING, logging.getLevelName(level)))
    # LiteLLM logs every failed fallback attempt (with the full provider error body) at ERROR level even when a
    # later fallback succeeds; a final failure still raises. Show those only with LOG_LEVEL=INFO/DEBUG.
    for noisy in ("LiteLLM", "LiteLLM Router", "LiteLLM Proxy", "litellm"):
        logging.getLogger(noisy).setLevel(logging.getLevelName(level) if level in {"DEBUG", "INFO"} else logging.CRITICAL)


def show(result: Any, title: str = "Result") -> None:
    """Pretty-print an agent result (markdown for text, JSON for models / dicts)."""
    if hasattr(result, "model_dump_json"):
        console.print(Panel.fit(result.model_dump_json(indent=2), title=title))
    elif isinstance(result, (dict, list)):
        console.print_json(data=result)
    else:
        console.print(Panel(Markdown(str(result)), title=title))


def run_async(factory: Callable[[], Awaitable[T]]) -> T:
    return asyncio.run(factory())


def make_cli(agent: str, run: Callable[[str], Any], example: str, *, default_tier: str | None = None,
             help_text: str = "") -> Any:
    """Standard Typer CLI for an agent: ``<agent> run [PROMPT]`` and ``<agent> config``."""
    import json
    import time

    import typer

    from agentkit.config import get_llm_config

    app = typer.Typer(help=help_text or f"{agent} agent", no_args_is_help=True, add_completion=False)

    @app.command("run")
    def run_cmd(prompt: str = typer.Argument(example, help="Task / question for the agent.")) -> None:
        """Run the agent once and print the result."""
        setup_logging()
        cfg = get_llm_config(agent, default_tier=default_tier)
        console.print(f"[dim]{agent} · {cfg.provider}/{cfg.model} (tier={cfg.tier}) · fallbacks={list(cfg.fallback_models)}[/]")
        start = time.perf_counter()
        result = run(prompt)
        show(result, title=agent)
        console.print(f"[dim]done in {time.perf_counter() - start:.1f}s[/]")

    @app.command("config")
    def config_cmd() -> None:
        """Show the resolved LLM configuration for this agent."""
        console.print_json(json.dumps(get_llm_config(agent, default_tier=default_tier).describe()))

    return app
