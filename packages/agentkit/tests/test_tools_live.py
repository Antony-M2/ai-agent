"""Hit every real public API once. Run with: uv run pytest -m live"""

import pytest

from agentkit import tools as t

pytestmark = pytest.mark.live


@pytest.mark.parametrize(("fn", "kwargs", "check"), [
    (t.search_wikipedia, {"query": "LangGraph OR LangChain", "limit": 3}, lambda r: len(r) >= 1),
    (t.get_wikipedia_page, {"title": "Python (programming language)", "max_chars": 500}, lambda r: "Python" in r["content"]),
    (t.search_arxiv, {"query": "LLM agents", "max_results": 2}, lambda r: len(r) == 2 and r[0]["title"]),
    (t.search_openalex, {"query": "retrieval augmented generation", "limit": 2}, lambda r: len(r) == 2),
    (t.lookup_doi, {"doi": "10.1038/nature14539"}, lambda r: r["title"] == "Deep learning"),
    (t.geocode_place, {"name": "Chennai"}, lambda r: r[0]["country_code"] == "IN"),
    (t.get_weather_for_place, {"place": "Berlin", "days": 2}, lambda r: len(r["daily"]) == 2),
    (t.recent_earthquakes, {"min_magnitude": 4.0, "days": 7, "limit": 3}, lambda r: len(r) >= 1),
    (t.public_holidays, {"country_code": "US", "year": 2026}, lambda r: any("Independence" in h["name"] for h in r)),
    (t.current_time, {"timezone": "Asia/Kolkata"}, lambda r: r["iso"].endswith("+05:30")),
    (t.get_exchange_rates, {"base": "USD", "symbols": "EUR,INR"}, lambda r: set(r["rates"]) == {"EUR", "INR"}),
    (t.convert_currency, {"amount": 100, "from_currency": "EUR", "to_currency": "USD"}, lambda r: r["result"] > 0),
    (t.get_crypto_prices, {"coin_ids": "bitcoin"}, lambda r: "bitcoin" in r),
    (t.get_world_bank_indicator, {"country_code": "IN", "indicator": "gdp", "years": 3}, lambda r: r["values"]),
    (t.get_country_info, {"name": "Japan"},
     lambda r: r["capital"] == ["Tokyo"] and r["capital_timezone"] == "Asia/Tokyo" and r["population"] > 100_000_000
     and r["currencies"] == {"JPY": "Japanese yen"} and "note" not in r),
    (t.get_country_info, {"name": "Kosovo"}, lambda r: r["iso2"] == "XK" and r["population"] > 1_000_000),
    (t.define_word, {"word": "agent"}, lambda r: r and r[0]["definitions"]),
    (t.search_books, {"query": "deep learning", "limit": 2}, lambda r: len(r) == 2),
    (t.get_github_repo, {"repo": "Antony-M2/ai-agent"}, lambda r: r["full_name"].lower() == "antony-m2/ai-agent"),
    (t.get_pypi_package, {"name": "httpx"}, lambda r: r["latest_version"]),
    (t.check_vulnerabilities, {"package": "jinja2", "version": "2.11.2"}, lambda r: len(r) >= 1),
    (t.search_stackoverflow, {"query": "python asyncio gather exceptions", "limit": 2}, lambda r: len(r) >= 1),
    (t.search_hackernews, {"query": "AI agents", "limit": 3}, lambda r: len(r) >= 1),
    (t.top_hackernews_stories, {"limit": 3}, lambda r: len(r) >= 1),
    (t.get_drug_label, {"drug_name": "ibuprofen"}, lambda r: r["indications"]),
    (t.top_adverse_reactions, {"drug_name": "metformin", "limit": 3}, lambda r: len(r["reactions"]) == 3),
    (t.search_clinical_trials, {"condition": "asthma", "limit": 2}, lambda r: len(r) >= 1),
    (t.search_remote_jobs, {"query": "python", "limit": 3}, lambda r: isinstance(r, list)),
    (t.search_hn_jobs, {"query": "python", "limit": 3}, lambda r: r["thread"].startswith("Ask HN") and r["posts"]),
    (t.fetch_url, {"url": "https://en.wikipedia.org/wiki/Intelligent_agent", "max_chars": 500}, lambda r: r["text"]),
])
def test_tool(fn, kwargs, check):
    assert check(fn(**kwargs))


def test_parse_requirements():
    reqs = t.parse_requirements('[project]\nname="x"\nversion="0"\ndependencies=["httpx==0.27.0", "rich>=13"]\n')
    assert reqs[0] == {"name": "httpx", "operator": "==", "version": "0.27.0"}
