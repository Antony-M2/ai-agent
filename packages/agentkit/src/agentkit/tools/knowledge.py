"""Encyclopedic & reference knowledge: Wikipedia, dictionary, Open Library, REST Countries."""

from __future__ import annotations

from typing import Any

from agentkit.tools._http import ToolError, get_json, truncate

WIKI_API = "https://en.wikipedia.org/w/api.php"


def search_wikipedia(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search English Wikipedia and return matching article titles with short snippets.

    Args:
        query: Free-text search query, e.g. "retrieval augmented generation".
        limit: Maximum number of results to return (1-10).
    """
    data = get_json(WIKI_API, params={
        "action": "query", "list": "search", "srsearch": query, "srlimit": max(1, min(limit, 10)),
        "format": "json", "formatversion": 2,
    })
    import re

    return [
        {"title": hit["title"], "snippet": re.sub(r"<[^>]+>", "", hit.get("snippet", "")),
         "url": f"https://en.wikipedia.org/wiki/{hit['title'].replace(' ', '_')}"}
        for hit in data.get("query", {}).get("search", [])
    ]


def get_wikipedia_page(title: str, max_chars: int = 6000) -> dict[str, Any]:
    """Fetch the plain-text content of a Wikipedia article (intro first, then sections).

    Args:
        title: Exact article title, e.g. "Large language model".
        max_chars: Maximum number of characters of article text to return.
    """
    data = get_json(WIKI_API, params={
        "action": "query", "prop": "extracts|info", "explaintext": 1, "redirects": 1, "inprop": "url",
        "titles": title, "format": "json", "formatversion": 2,
    })
    pages = data.get("query", {}).get("pages", [])
    if not pages or pages[0].get("missing"):
        raise ToolError(f"No Wikipedia article titled {title!r}. Use search_wikipedia first.")
    page = pages[0]
    return {"title": page["title"], "url": page.get("fullurl"),
            "content": truncate(page.get("extract", ""), max_chars)}


def define_word(word: str) -> list[dict[str, Any]]:
    """Look up English definitions, phonetics, parts of speech and examples for a word.

    Args:
        word: A single English word, e.g. "serendipity".
    """
    data = get_json(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word.strip().lower()}")
    out = []
    for entry in data[:2]:
        for meaning in entry.get("meanings", [])[:4]:
            out.append({
                "word": entry.get("word"),
                "phonetic": entry.get("phonetic"),
                "part_of_speech": meaning.get("partOfSpeech"),
                "definitions": [
                    {"definition": d.get("definition"), "example": d.get("example")}
                    for d in meaning.get("definitions", [])[:3]
                ],
                "synonyms": meaning.get("synonyms", [])[:8],
            })
    return out


def search_books(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search Open Library for books by title, author or subject.

    Args:
        query: Search text, e.g. "designing data intensive applications".
        limit: Maximum number of books to return (1-20).
    """
    data = get_json("https://openlibrary.org/search.json", params={
        "q": query, "limit": max(1, min(limit, 20)),
        "fields": "key,title,author_name,first_publish_year,edition_count,subject,isbn,ratings_average",
    })
    return [
        {"title": d.get("title"), "authors": d.get("author_name", [])[:3],
         "first_publish_year": d.get("first_publish_year"), "editions": d.get("edition_count"),
         "subjects": d.get("subject", [])[:6], "isbn": (d.get("isbn") or [None])[0],
         "rating": d.get("ratings_average"), "url": f"https://openlibrary.org{d['key']}"}
        for d in data.get("docs", [])
    ]


def get_country_info(name: str) -> dict[str, Any]:
    """Get facts about a country: capital, population, area, region, languages, currencies, timezones.

    Uses REST Countries; if it is unavailable, falls back to the World Bank country API (fewer fields).

    Args:
        name: Country name or ISO code, e.g. "Japan" or "JP".
    """
    try:
        return _restcountries(name)
    except ToolError as exc:
        fallback = _worldbank_country(name)
        fallback["note"] = f"REST Countries unavailable ({str(exc)[:120]}); World Bank data shown."
        return fallback


# Common names that the World Bank spells differently (it uses e.g. "Korea, Rep." and "Turkiye").
_COUNTRY_ALIASES = {
    "south korea": "KOR", "north korea": "PRK", "turkey": "TUR", "usa": "USA", "us": "USA", "america": "USA",
    "uk": "GBR", "britain": "GBR", "great britain": "GBR", "england": "GBR", "russia": "RUS", "laos": "LAO",
    "syria": "SYR", "czech republic": "CZE", "ivory coast": "CIV", "vietnam": "VNM", "iran": "IRN",
    "egypt": "EGY", "venezuela": "VEN", "slovakia": "SVK", "kyrgyzstan": "KGZ", "macedonia": "MKD",
}


def _norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum())


def _match_country(items: list[dict[str, Any]], name: str, names: Any) -> dict[str, Any] | None:
    """Best match for ``name`` among ``items``; ``names(item)`` yields the item's codes and names.

    Matching ignores case, spaces and punctuation; exact matches win over substring matches.
    """
    alias = _COUNTRY_ALIASES.get(name.strip().lower())
    wanted = _norm(alias or name)
    for exact in (True, False):
        for item in items:
            candidates = [_norm(n) for n in names(item) if n]
            if (wanted in candidates) if exact else any(wanted in c for c in candidates):
                return item
    return None


def _restcountries(name: str) -> dict[str, Any]:
    fields = "name,cca2,cca3,capital,population,area,region,subregion,languages,currencies,timezones,latlng,borders"
    url = (f"https://restcountries.com/v3.1/alpha/{name}" if len(name) in (2, 3) and name.isupper()
           else f"https://restcountries.com/v3.1/name/{name}")
    data = get_json(url, params={"fields": fields})
    items = data if isinstance(data, list) else [data]
    # The legacy v3.1 endpoint may redirect to a full dataset dump: pick the right country client-side.
    item = _match_country(items, name, lambda c: [c.get("cca2"), c.get("cca3"), c["name"].get("common"),
                                                 c["name"].get("official"), *(c.get("altSpellings") or [])])
    if item is None:
        raise ToolError(f"Country {name!r} not found in REST Countries")
    return {
        "name": item["name"]["common"], "official_name": item["name"].get("official"),
        "iso2": item.get("cca2"), "iso3": item.get("cca3"), "capital": item.get("capital"),
        "population": item.get("population"), "area_km2": item.get("area"),
        "region": item.get("region"), "subregion": item.get("subregion"),
        "languages": list((item.get("languages") or {}).values()),
        "currencies": {k: v.get("name") for k, v in (item.get("currencies") or {}).items()},
        "timezones": item.get("timezones"), "latlng": item.get("latlng"), "borders": item.get("borders"),
        "source": "https://restcountries.com",
    }


def _worldbank_country(name: str) -> dict[str, Any]:
    data = get_json("https://api.worldbank.org/v2/country", params={"format": "json", "per_page": 400})
    countries = [c for c in data[1] if c["region"]["id"] != "NA"]  # drop aggregates such as "World"
    item = _match_country(countries, name, lambda c: [c["iso2Code"], c["id"], c["name"]])
    if item is None:
        raise ToolError(f"Country {name!r} not found")
    population = None
    try:
        values = get_json(f"https://api.worldbank.org/v2/country/{item['id']}/indicator/SP.POP.TOTL",
                          params={"format": "json", "mrnev": 1})
        population = values[1][0]["value"] if len(values) > 1 and values[1] else None
    except ToolError:
        pass
    return {
        "name": item["name"], "iso2": item["iso2Code"], "iso3": item["id"], "capital": [item["capitalCity"]],
        "population": population, "region": item["region"]["value"], "income_level": item["incomeLevel"]["value"],
        "latlng": [float(item["latitude"] or 0), float(item["longitude"] or 0)],
        "source": "https://data.worldbank.org",
    }
