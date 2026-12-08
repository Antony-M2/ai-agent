"""Generic web access: fetch a page as readable text; remote job listings."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

from agentkit.tools._http import ToolError, get, get_json, truncate


class _TextExtractor(HTMLParser):
    _SKIP = frozenset({"script", "style", "noscript", "svg", "nav", "footer", "header", "form"})
    _BLOCK = frozenset({"p", "div", "li", "h1", "h2", "h3", "h4", "tr", "br", "section", "article"})

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.title = ""
        self._skip = 0
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in self._SKIP:
            self._skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag in self._BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP and self._skip:
            self._skip -= 1
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        elif not self._skip:
            self.parts.append(data)


def html_to_text(markup: str) -> tuple[str, str]:
    parser = _TextExtractor()
    parser.feed(markup)
    text = re.sub(r"[ \t]+", " ", "".join(parser.parts))
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    return parser.title.strip(), text


def fetch_url(url: str, max_chars: int = 8000) -> dict[str, Any]:
    """Download a web page (HTML, JSON or plain text) and return its readable text.

    Args:
        url: Absolute http(s) URL.
        max_chars: Maximum characters of text to return.
    """
    if urlparse(url).scheme not in ("http", "https"):
        raise ToolError("Only http(s) URLs are supported")
    response = get(url, headers={"Accept": "text/html,application/json,text/plain;q=0.9,*/*;q=0.5"})
    content_type = response.headers.get("content-type", "")
    if "html" in content_type:
        title, text = html_to_text(response.text)
    else:
        title, text = "", response.text
    return {"url": str(response.url), "title": title, "content_type": content_type.split(";")[0],
            "text": truncate(text, max_chars)}


def search_remote_jobs(query: str = "", category: str = "", limit: int = 10) -> list[dict[str, Any]]:
    """List current remote jobs from Remotive's public feed, filtered by keywords.

    Note: the public feed holds only Remotive's latest jobs (a few dozen at most) and ignores server-side search,
    so filtering happens here. For developer roles prefer ``search_hn_jobs``.

    Args:
        query: Keywords; a job matches if any keyword appears in its title, tags, category or description.
        category: Optional category name filter, e.g. "Software Development" or "Data" (substring match).
        limit: Maximum number of jobs (1-50).
    """
    data = get_json("https://remotive.com/api/remote-jobs") or {}
    words = [w.lower() for w in query.split() if len(w) > 1]
    out = []
    for j in data.get("jobs", []):
        description = html_to_text(j.get("description", ""))[1]
        haystack = " ".join([j["title"], j.get("category") or "", " ".join(j.get("tags", [])), description]).lower()
        if words and not any(w in haystack for w in words):
            continue
        if category and category.lower() not in (j.get("category") or "").lower():
            continue
        out.append({"title": j["title"], "company": j["company_name"], "category": j.get("category"),
                    "job_type": j.get("job_type"), "location": j.get("candidate_required_location"),
                    "salary": j.get("salary") or None, "published": (j.get("publication_date") or "")[:10],
                    "tags": j.get("tags", [])[:8], "url": j["url"], "description": truncate(description, 600)})
    return out[: max(1, min(limit, 50))]


def search_hn_jobs(query: str, limit: int = 10, remote_only: bool = False) -> dict[str, Any]:
    """Search job posts in the latest Hacker News "Ask HN: Who is hiring?" thread (mostly software roles).

    Args:
        query: Keywords matched by Algolia full-text search, e.g. "python llm" or "fastapi".
        limit: Maximum number of posts (1-50).
        remote_only: Keep only posts that mention REMOTE.
    """
    stories = get_json("https://hn.algolia.com/api/v1/search_by_date",
                       params={"tags": "story,author_whoishiring", "hitsPerPage": 10})
    thread = next((h for h in stories["hits"] if h["title"].startswith("Ask HN: Who is hiring?")), None)
    if thread is None:
        raise ToolError("Could not find the latest 'Who is hiring?' thread")
    hits = get_json("https://hn.algolia.com/api/v1/search",
                    params={"tags": f"comment,story_{thread['objectID']}", "query": query,
                            "hitsPerPage": max(1, min(limit * (2 if remote_only else 1), 100))})["hits"]
    posts = []
    for h in hits:
        text = html_to_text(f"<div>{h.get('comment_text') or ''}</div>")[1]
        if remote_only and "remote" not in text.lower():
            continue
        posts.append({"headline": text.split("\n", 1)[0][:200], "author": h.get("author"),
                      "posted": (h.get("created_at") or "")[:10],
                      "url": f"https://news.ycombinator.com/item?id={h['objectID']}", "text": truncate(text, 900)})
    return {"thread": thread["title"], "thread_url": f"https://news.ycombinator.com/item?id={thread['objectID']}",
            "posts": posts[: max(1, min(limit, 50))]}
