"""``agentkit`` command line: inspect configuration and check provider connectivity."""

from __future__ import annotations

import json
import time

import typer
from rich.console import Console
from rich.table import Table

from agentkit.config import CATALOG, Provider, Tier, find_env_file, get_llm_config
from agentkit.llm import LLMError, complete_with_model

app = typer.Typer(help="Common LLM driver for all agents.", no_args_is_help=True)
console = Console()


@app.command()
def config(agent: str = typer.Option(None, help="Agent slug, to include its overrides.")) -> None:
    """Print the resolved LLM configuration."""
    console.print(f"env file: {find_env_file() or '(none)'}")
    console.print_json(json.dumps(get_llm_config(agent).describe()))


@app.command()
def models(markdown: bool = typer.Option(False, "--markdown", help="Print a Markdown table.")) -> None:
    """Show the model used for every provider x tier."""
    if markdown:
        tiers = [t.value for t in Tier]
        print("| Provider | " + " | ".join(f"`{t}`" for t in tiers) + " | Default fallbacks | API key |")
        print("|---|" + "---|" * len(tiers) + "---|---|")
        for provider, spec in CATALOG.items():
            fallbacks = ", ".join(spec.fallbacks) or "—"
            print(f"| {provider.value} | " + " | ".join(f"`{spec.models[t]}`" for t in Tier)
                  + f" | {fallbacks} | `{' / '.join(spec.api_key_envs)}` |")
        return
    table = Table("provider", *[t.value for t in Tier], "key variable")
    for provider, spec in CATALOG.items():
        table.add_row(provider.value, *[spec.models[t] for t in Tier], " / ".join(spec.api_key_envs))
    console.print(table)


@app.command()
def doctor(
    provider: Provider = typer.Option(None, help="Provider to test (default: LLM_PROVIDER)."),
    tier: list[Tier] = typer.Option(None, help="Tier(s) to test (default: all)."),
) -> None:
    """Send a tiny prompt to each tier's model and report latency."""
    failures = 0
    for t in tier or list(Tier):
        cfg = get_llm_config(provider=provider, tier=t, max_tokens=256)
        start = time.perf_counter()
        try:
            reply, used = complete_with_model("Reply with the single word: pong", cfg)
            console.print(f"[green]OK[/] {cfg.provider}/{t.value} {cfg.model} -> {reply.strip()!r} via {used} "
                          f"({time.perf_counter() - start:.1f}s)")
        except (LLMError, RuntimeError) as exc:
            failures += 1
            console.print(f"[red]FAIL[/] {cfg.provider}/{t.value} {cfg.model}: {str(exc)[:400]}")
    raise typer.Exit(1 if failures else 0)


if __name__ == "__main__":
    app()
