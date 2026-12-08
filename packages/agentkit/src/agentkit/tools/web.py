"""Generic web access: fetch a page as readable text; remote job listings."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

from agentkit.tools._http import ToolError, get, get_json, truncate


class _TextExtractor(HTMLParser):
    _SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form"}
    _BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "tr", "br", "section", "article"}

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


def search_remote_jobs(query: str, category: str = "", limit: int = 10) -> list[dict[str, Any]]:
    """Search current remote job listings on Remotive.

    Args:
        query: Keywords, e.g. "python ai engineer".
        category: Optional Remotive category slug, e.g. "software-dev" or "data".
        limit: Maximum number of jobs (1-50).
    """
    data = get_json("https://remotive.com/api/remote-jobs",
                    params={"search": query, "category": category or None, "limit": max(1, min(limit, 50))})
    return [{"title": j["title"], "company": j["company_name"], "category": j.get("category"),
             "job_type": j.get("job_type"), "location": j.get("candidate_required_location"),
             "salary": j.get("salary") or None, "published": (j.get("publication_date") or "")[:10],
             "tags": j.get("tags", [])[:8], "url": j["url"],
             "description": truncate(html_to_text(j.get("description", ""))[1], 600)}
            for j in data.get("jobs", [])[:limit]]
