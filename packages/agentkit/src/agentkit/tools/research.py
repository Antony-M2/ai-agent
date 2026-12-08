"""Scholarly research: arXiv, OpenAlex, Crossref."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any

from agentkit.tools._http import get, get_json, truncate

_ATOM = {"a": "http://www.w3.org/2005/Atom"}


def search_arxiv(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Search arXiv preprints (newest relevant first) and return title, authors, abstract and links.

    Args:
        query: Search terms, e.g. "LLM agents tool use". Field prefixes like ti: or au: are allowed.
        max_results: Maximum number of papers (1-20).
    """
    q = query if ":" in query else " AND ".join(f"all:{w}" for w in query.split())
    xml = get("https://export.arxiv.org/api/query", params={
        "search_query": q, "start": 0, "max_results": max(1, min(max_results, 20)),
        "sortBy": "relevance", "sortOrder": "descending",
    }).text
    root = ET.fromstring(xml)
    papers = []
    for entry in root.findall("a:entry", _ATOM):
        def text(tag: str, e: ET.Element = entry) -> str:
            node = e.find(tag, _ATOM)
            return " ".join((node.text or "").split()) if node is not None else ""

        papers.append({
            "title": text("a:title"),
            "authors": [text("a:name", a) for a in entry.findall("a:author", _ATOM)][:6],
            "published": text("a:published")[:10],
            "summary": truncate(text("a:summary"), 1200),
            "url": text("a:id"),
            "pdf": next((link.get("href") for link in entry.findall("a:link", _ATOM)
                         if link.get("title") == "pdf"), None),
        })
    return papers


def search_openalex(query: str, limit: int = 5, from_year: int | None = None) -> list[dict[str, Any]]:
    """Search peer-reviewed and preprint literature in OpenAlex, sorted by relevance.

    Args:
        query: Search terms, e.g. "retrieval augmented generation evaluation".
        limit: Maximum number of works (1-25).
        from_year: Only include works published in or after this year.
    """
    params: dict[str, Any] = {"search": query, "per-page": max(1, min(limit, 25)),
                              "select": "id,doi,title,publication_year,cited_by_count,authorships,primary_location,open_access"}
    if from_year:
        params["filter"] = f"from_publication_date:{from_year}-01-01"
    data = get_json("https://api.openalex.org/works", params=params)
    out = []
    for w in data.get("results", []):
        loc = w.get("primary_location") or {}
        out.append({
            "title": w.get("title"), "year": w.get("publication_year"), "doi": w.get("doi"),
            "citations": w.get("cited_by_count"),
            "authors": [a["author"]["display_name"] for a in w.get("authorships", [])[:5]],
            "venue": (loc.get("source") or {}).get("display_name"),
            "open_access_url": (w.get("open_access") or {}).get("oa_url"),
        })
    return out


def lookup_doi(doi: str) -> dict[str, Any]:
    """Resolve a DOI through Crossref and return citation metadata.

    Args:
        doi: A DOI such as "10.48550/arXiv.2210.03629" (a full https://doi.org/ URL also works).
    """
    doi = doi.removeprefix("https://doi.org/").removeprefix("doi:")
    m = get_json(f"https://api.crossref.org/works/{doi}")["message"]
    return {
        "doi": m.get("DOI"), "title": (m.get("title") or [None])[0], "type": m.get("type"),
        "publisher": m.get("publisher"), "container": (m.get("container-title") or [None])[0],
        "issued": "-".join(str(p) for p in (m.get("issued", {}).get("date-parts") or [[None]])[0] if p),
        "authors": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in m.get("author", [])[:8]],
        "references": m.get("references-count"), "cited_by": m.get("is-referenced-by-count"),
        "url": m.get("URL"),
    }
