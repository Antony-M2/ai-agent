"""Encyclopedic & reference knowledge: Wikipedia, dictionary, Open Library, country facts."""

from __future__ import annotations

import functools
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
    """Get facts about a country: capital, population, area, region, languages, currencies, borders, time zone.

    Facts come from the open mledoze/countries dataset (the data REST Countries was built on), population from
    the World Bank (latest year) and the capital's time zone from Open-Meteo. If the dataset cannot be
    fetched, World Bank data is returned (fewer fields).

    Args:
        name: Country name or ISO code, e.g. "Japan" or "JP".
    """
    try:
        return _dataset_country(name)
    except ToolError as exc:
        fallback = _worldbank_country(name)
        fallback["note"] = f"Country dataset unavailable ({str(exc)[:120]}); World Bank data shown."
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


# A tagged release, so the data (and its shape) only changes when this pin is moved.
COUNTRIES_DATASET = "https://raw.githubusercontent.com/mledoze/countries/v4.1.1/countries.json"


@functools.cache
def _countries() -> tuple[dict[str, Any], ...]:
    data = get_json(COUNTRIES_DATASET)
    if not isinstance(data, list) or not data:
        raise ToolError("Country dataset returned no countries")
    return tuple(data)


def _dataset_country(name: str) -> dict[str, Any]:
    item = _match_country(list(_countries()), name, lambda c: [
        c.get("cca2"), c.get("cca3"), c["name"].get("common"), c["name"].get("official"), *(c.get("altSpellings") or [])])
    if item is None:
        raise ToolError(f"Country {name!r} not found")
    population, year = _worldbank_population(_WORLD_BANK_CODES.get(item["cca3"], item["cca3"]))
    capital = item.get("capital") or []
    return {
        "name": item["name"]["common"], "official_name": item["name"].get("official"),
        "iso2": item.get("cca2"), "iso3": item.get("cca3"), "capital": capital,
        "capital_timezone": _capital_timezone(capital[0], item.get("cca2")) if capital else None,
        "population": population, "population_year": year, "area_km2": item.get("area"),
        "region": item.get("region"), "subregion": item.get("subregion"),
        "languages": list((item.get("languages") or {}).values()),
        "currencies": {k: v.get("name") for k, v in (item.get("currencies") or {}).items()},
        "calling_codes": [(item.get("idd") or {}).get("root", "") + s for s in (item.get("idd") or {}).get("suffixes", [])][:3],
        "latlng": item.get("latlng"), "borders": item.get("borders"), "landlocked": item.get("landlocked"),
        "sources": ["https://github.com/mledoze/countries", "https://data.worldbank.org", "https://open-meteo.com"],
    }


# Where the World Bank's code differs from ISO 3166 / the dataset (Kosovo has no ISO code).
_WORLD_BANK_CODES = {"UNK": "XKX"}


def _worldbank_population(iso3: str) -> tuple[int | None, str | None]:
    """Latest World Bank population figure and its year (``None`` if the World Bank has none)."""
    try:
        values = get_json(f"https://api.worldbank.org/v2/country/{iso3}/indicator/SP.POP.TOTL",
                          params={"format": "json", "mrnev": 1})
    except ToolError:
        return None, None
    rows = values[1] if isinstance(values, list) and len(values) > 1 and values[1] else []
    return (rows[0]["value"], rows[0]["date"]) if rows else (None, None)


def _capital_timezone(capital: str, iso2: str | None) -> str | None:
    """IANA time zone of the capital, from Open-Meteo geocoding (``None`` if it cannot be found)."""
    from agentkit.tools.geo import geocode_place

    try:
        places = geocode_place(capital, count=5)
    except ToolError:
        return None
    match = next((p for p in places if iso2 and p["country_code"] == iso2), None)
    return (match or {}).get("timezone")


def _worldbank_country(name: str) -> dict[str, Any]:
    data = get_json("https://api.worldbank.org/v2/country", params={"format": "json", "per_page": 400})
    countries = [c for c in data[1] if c["region"]["id"] != "NA"]  # drop aggregates such as "World"
    item = _match_country(countries, name, lambda c: [c["iso2Code"], c["id"], c["name"]])
    if item is None:
        raise ToolError(f"Country {name!r} not found")
    population, year = _worldbank_population(item["id"])
    return {
        "name": item["name"], "iso2": item["iso2Code"], "iso3": item["id"], "capital": [item["capitalCity"]],
        "population": population, "population_year": year, "region": item["region"]["value"],
        "income_level": item["incomeLevel"]["value"],
        "latlng": [float(item["latitude"] or 0), float(item["longitude"] or 0)],
        "source": "https://data.worldbank.org",
    }
