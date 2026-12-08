"""Real-world tools shared by all agents.

Every tool is a plain, fully type-annotated Python function with a Google-style docstring, so
it can be registered unchanged with LangChain, Pydantic AI, OpenAI Agents, CrewAI, LlamaIndex,
smolagents, Agno, Google ADK, Microsoft Agent Framework, DSPy and MCP.
"""

from agentkit.tools._http import ToolError
from agentkit.tools.dev import (
    check_vulnerabilities,
    get_github_compare,
    get_github_file,
    get_github_pull_request,
    get_github_repo,
    get_github_user,
    get_pypi_package,
    get_stackoverflow_answer,
    list_github_pull_requests,
    list_github_releases,
    parse_requirements,
    search_github_repositories,
    search_hackernews,
    search_stackoverflow,
    top_hackernews_stories,
)
from agentkit.tools.finance import (
    convert_currency,
    get_crypto_prices,
    get_exchange_rates,
    get_historical_rates,
    get_world_bank_indicator,
    search_crypto,
    top_cryptocurrencies,
)
from agentkit.tools.geo import (
    current_time,
    geocode_place,
    get_weather_for_place,
    get_weather_forecast,
    public_holidays,
    recent_earthquakes,
)
from agentkit.tools.health import get_drug_label, search_clinical_trials, top_adverse_reactions
from agentkit.tools.knowledge import define_word, get_country_info, get_wikipedia_page, search_books, search_wikipedia
from agentkit.tools.research import lookup_doi, search_arxiv, search_openalex
from agentkit.tools.web import fetch_url, html_to_text, search_hn_jobs, search_remote_jobs

__all__ = [
    "ToolError",
    "check_vulnerabilities",
    "convert_currency",
    "current_time",
    "define_word",
    "fetch_url",
    "geocode_place",
    "get_country_info",
    "get_crypto_prices",
    "get_drug_label",
    "get_exchange_rates",
    "get_github_compare",
    "get_github_file",
    "get_github_pull_request",
    "get_github_repo",
    "get_github_user",
    "get_historical_rates",
    "get_pypi_package",
    "get_stackoverflow_answer",
    "get_weather_for_place",
    "get_weather_forecast",
    "get_wikipedia_page",
    "get_world_bank_indicator",
    "html_to_text",
    "list_github_pull_requests",
    "list_github_releases",
    "lookup_doi",
    "parse_requirements",
    "public_holidays",
    "recent_earthquakes",
    "search_arxiv",
    "search_books",
    "search_clinical_trials",
    "search_crypto",
    "search_github_repositories",
    "search_hackernews",
    "search_hn_jobs",
    "search_openalex",
    "search_remote_jobs",
    "search_stackoverflow",
    "search_wikipedia",
    "top_adverse_reactions",
    "top_cryptocurrencies",
    "top_hackernews_stories",
]


def safe(fn):  # type: ignore[no-untyped-def]
    """Wrap a tool so failures are returned to the model as ``{"error": ...}`` instead of raising.

    Signature, type hints and docstring are preserved, so every framework builds the same schema.
    """
    import functools
    import inspect

    if inspect.iscoroutinefunction(fn):
        @functools.wraps(fn)
        async def async_wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            try:
                return await fn(*args, **kwargs)
            except Exception as exc:  # the model decides how to recover
                return {"error": f"{type(exc).__name__}: {exc}"}

        return async_wrapper

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # the model decides how to recover
            return {"error": f"{type(exc).__name__}: {exc}"}

    return wrapper


def safe_tools(*fns):  # type: ignore[no-untyped-def]
    """``[safe(f) for f in fns]``."""
    return [safe(f) for f in fns]


__all__ += ["safe", "safe_tools"]
