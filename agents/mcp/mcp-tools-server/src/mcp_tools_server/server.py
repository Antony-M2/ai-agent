"""MCP Real-World Tools Server (FastMCP).

Exposes live public-API tools, two resources and a prompt to any MCP client (Claude Desktop/Code, Cursor,
VS Code, the mcp-client-agent in this repo, ...).

Serve it::

    uv run mcp-tools-server-serve                         # stdio (for desktop clients)
    uv run mcp-tools-server-serve --transport http --port 8765   # streamable HTTP at http://127.0.0.1:8765/mcp
"""

from __future__ import annotations

import argparse
import json
import tomllib
from pathlib import Path
from typing import Any

from fastmcp import FastMCP

from agentkit.tools import (
    check_vulnerabilities,
    convert_currency,
    get_exchange_rates,
    get_weather_for_place,
    get_wikipedia_page,
    search_arxiv,
    search_wikipedia,
)

CATALOG = Path(__file__).resolve().parents[5] / "catalog.toml"

mcp = FastMCP(
    "real-world-tools",
    instructions=("Live data tools: weather (Open-Meteo), Wikipedia, ECB exchange rates (Frankfurter), arXiv "
                  "papers and OSV vulnerability lookups. All data comes from public APIs at call time."),
    mask_error_details=False,
)

for fn in (get_weather_for_place, search_wikipedia, get_wikipedia_page, convert_currency, get_exchange_rates,
           search_arxiv, check_vulnerabilities):
    mcp.tool(fn)


@mcp.resource("agents://catalog", mime_type="application/json")
def agent_catalog() -> str:
    """The 50 example agents in this repository (slug, framework, title, summary)."""
    data = tomllib.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else {"agents": []}
    return json.dumps([{k: a[k] for k in ("slug", "stack", "title", "summary")} for a in data["agents"]], indent=2)


@mcp.resource("weather://{place}", mime_type="application/json")
def weather_resource(place: str) -> str:
    """Current weather and 3-day forecast for a place, as a readable resource."""
    return json.dumps(get_weather_for_place(place, days=3), indent=2)


@mcp.prompt
def research_brief(topic: str) -> str:
    """A prompt that asks the model to research a topic with this server's tools."""
    return (f"Research '{topic}'. Use search_wikipedia / get_wikipedia_page for background and search_arxiv for "
            "the latest papers. Write a short brief with key facts, 3 recent papers and links.")


async def selftest() -> dict[str, Any]:
    """Exercise the server through an in-memory MCP client (same protocol path a real client uses)."""
    from fastmcp import Client

    async with Client(mcp) as client:
        tools = [t.name for t in await client.list_tools()]
        resources = [str(r.uri) for r in await client.list_resources()]
        templates = [t.uri_template for t in await client.list_resource_templates()]
        prompts = [p.name for p in await client.list_prompts()]
        fx = await client.call_tool("convert_currency", {"amount": 100, "from_currency": "NOK", "to_currency": "EUR"})
        vulns = await client.call_tool("check_vulnerabilities", {"package": "jinja2", "version": "2.11.2"})
        catalog = await client.read_resource("agents://catalog")
    return {"tools": tools, "resources": resources, "resource_templates": templates, "prompts": prompts,
            "sample_convert_currency": fx.structured_content or fx.data,
            "sample_check_vulnerabilities": f"{len(vulns.structured_content.get('result', []))} advisories",
            "catalog_agents": len(json.loads(catalog[0].text))}


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the real-world tools over MCP.")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.transport == "http":
        mcp.run(transport="http", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
