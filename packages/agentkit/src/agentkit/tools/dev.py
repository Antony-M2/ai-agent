"""Developer tools: GitHub, PyPI, OSV vulnerability DB, Stack Overflow, Hacker News."""

from __future__ import annotations

import html
import re
import tomllib
from typing import Any

from agentkit.config import env
from agentkit.tools._http import ToolError, get, get_json, post_json, truncate


def _gh_headers() -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token := env("GITHUB_TOKEN") or env("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_github_repo(repo: str) -> dict[str, Any]:
    """Get metadata and health stats for a public GitHub repository.

    Args:
        repo: Repository in "owner/name" form, e.g. "langchain-ai/langgraph".
    """
    r = get_json(f"https://api.github.com/repos/{repo}", headers=_gh_headers())
    return {k: r.get(k) for k in ("full_name", "description", "html_url", "language", "stargazers_count",
                                   "forks_count", "open_issues_count", "subscribers_count", "created_at",
                                   "pushed_at", "default_branch", "topics", "archived")} | {
        "license": (r.get("license") or {}).get("spdx_id")}


def list_github_releases(repo: str, limit: int = 5) -> list[dict[str, Any]]:
    """List the latest releases of a GitHub repository with their notes.

    Args:
        repo: Repository in "owner/name" form.
        limit: Maximum number of releases (1-20).
    """
    data = get_json(f"https://api.github.com/repos/{repo}/releases",
                    params={"per_page": max(1, min(limit, 20))}, headers=_gh_headers())
    return [{"tag": r["tag_name"], "name": r.get("name"), "published_at": r.get("published_at"),
             "prerelease": r.get("prerelease"), "notes": truncate(r.get("body") or "", 1500)} for r in data]


def list_github_pull_requests(repo: str, state: str = "open", limit: int = 5) -> list[dict[str, Any]]:
    """List pull requests of a GitHub repository.

    Args:
        repo: Repository in "owner/name" form.
        state: "open", "closed" or "all".
        limit: Maximum number of pull requests (1-30).
    """
    data = get_json(f"https://api.github.com/repos/{repo}/pulls",
                    params={"state": state, "per_page": max(1, min(limit, 30))}, headers=_gh_headers())
    return [{"number": p["number"], "title": p["title"], "user": p["user"]["login"], "state": p["state"],
             "created_at": p["created_at"], "url": p["html_url"], "draft": p.get("draft")} for p in data]


def get_github_pull_request(repo: str, number: int, max_patch_chars: int = 12000) -> dict[str, Any]:
    """Get a pull request's description and changed files with their unified-diff patches.

    Args:
        repo: Repository in "owner/name" form.
        number: Pull request number.
        max_patch_chars: Maximum total characters of diff to return.
    """
    pr = get_json(f"https://api.github.com/repos/{repo}/pulls/{number}", headers=_gh_headers())
    files = get_json(f"https://api.github.com/repos/{repo}/pulls/{number}/files",
                     params={"per_page": 100}, headers=_gh_headers())
    budget, changed = max_patch_chars, []
    for f in files:
        patch = f.get("patch") or ""
        changed.append({"filename": f["filename"], "status": f["status"], "additions": f["additions"],
                        "deletions": f["deletions"], "patch": truncate(patch, max(0, budget))})
        budget -= len(patch)
    return {"number": pr["number"], "title": pr["title"], "author": pr["user"]["login"],
            "body": truncate(pr.get("body") or "", 3000), "base": pr["base"]["ref"], "head": pr["head"]["ref"],
            "url": pr["html_url"], "files": changed}


def get_github_compare(repo: str, base: str, head: str, max_patch_chars: int = 12000) -> dict[str, Any]:
    """Compare two branches / tags / commits and return the commits and per-file diffs.

    Args:
        repo: Repository in "owner/name" form.
        base: Base branch, tag or SHA, e.g. "main".
        head: Head branch, tag or SHA to compare against base.
        max_patch_chars: Maximum total characters of diff to return.
    """
    data = get_json(f"https://api.github.com/repos/{repo}/compare/{base}...{head}", headers=_gh_headers())
    budget, changed = max_patch_chars, []
    for f in data.get("files", []):
        patch = f.get("patch") or ""
        changed.append({"filename": f["filename"], "status": f["status"], "additions": f["additions"],
                        "deletions": f["deletions"], "patch": truncate(patch, max(0, budget))})
        budget -= len(patch)
    return {"status": data.get("status"), "ahead_by": data.get("ahead_by"), "url": data.get("html_url"),
            "commits": [{"sha": c["sha"][:7], "message": c["commit"]["message"].splitlines()[0],
                         "author": (c.get("author") or {}).get("login")} for c in data.get("commits", [])[-20:]],
            "files": changed}


def get_github_user(login: str) -> dict[str, Any]:
    """Get a GitHub user's or organisation's public profile and their most recently pushed repositories.

    Args:
        login: GitHub username or organisation name, e.g. "huggingface".
    """
    u = get_json(f"https://api.github.com/users/{login}", headers=_gh_headers())
    repos = get_json(f"https://api.github.com/users/{login}/repos",
                     params={"sort": "pushed", "per_page": 10}, headers=_gh_headers())
    return {"login": u["login"], "type": u.get("type"), "name": u.get("name"), "bio": u.get("bio"),
            "company": u.get("company"), "location": u.get("location"), "blog": u.get("blog"),
            "public_repos": u.get("public_repos"), "followers": u.get("followers"), "created_at": u.get("created_at"),
            "recent_repos": [{"name": r["name"], "description": r.get("description"), "language": r.get("language"),
                              "stars": r["stargazers_count"], "fork": r["fork"], "pushed_at": r["pushed_at"]}
                             for r in repos]}


def search_github_repositories(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search GitHub repositories, most-starred first.

    Args:
        query: GitHub search query, e.g. "ai agents language:python".
        limit: Maximum number of repositories (1-20).
    """
    data = get_json("https://api.github.com/search/repositories",
                    params={"q": query, "sort": "stars", "per_page": max(1, min(limit, 20))}, headers=_gh_headers())
    return [{"repo": r["full_name"], "description": r.get("description"), "stars": r["stargazers_count"],
             "language": r.get("language"), "updated": r.get("pushed_at"), "url": r["html_url"]}
            for r in data.get("items", [])]


def get_github_file(repo: str, path: str, ref: str | None = None, max_chars: int = 8000) -> str:
    """Read a text file from a public GitHub repository.

    Args:
        repo: Repository in "owner/name" form.
        path: File path inside the repository, e.g. "README.md".
        ref: Optional branch, tag or commit SHA.
        max_chars: Maximum characters to return.
    """
    headers = _gh_headers() | {"Accept": "application/vnd.github.raw+json"}
    return truncate(get(f"https://api.github.com/repos/{repo}/contents/{path}", params={"ref": ref},
                        headers=headers).text, max_chars)


def get_pypi_package(name: str) -> dict[str, Any]:
    """Get the latest version, summary, Python requirement and release date of a PyPI package.

    Args:
        name: Package name on PyPI, e.g. "langgraph".
    """
    data = get_json(f"https://pypi.org/pypi/{name}/json")
    info = data["info"]
    files = data["releases"].get(info["version"]) or [{}]
    return {"name": info["name"], "latest_version": info["version"], "summary": info.get("summary"),
            "requires_python": info.get("requires_python"), "released": (files[0].get("upload_time") or "")[:10],
            "license": info.get("license_expression") or info.get("license"),
            "homepage": (info.get("project_urls") or {}).get("Homepage") or info.get("home_page"),
            "yanked": bool(files[0].get("yanked"))}


def parse_requirements(text: str) -> list[dict[str, str | None]]:
    """Parse a requirements.txt or pyproject.toml text into name / pinned-version pairs.

    Args:
        text: Contents of a requirements.txt or pyproject.toml file.
    """
    lines: list[str] = []
    if "[project]" in text or "[tool." in text:
        data = tomllib.loads(text)
        lines = list(data.get("project", {}).get("dependencies", []))
        for group in data.get("dependency-groups", {}).values():
            lines += [g for g in group if isinstance(g, str)]
    else:
        lines = [ln.split("#")[0].strip() for ln in text.splitlines()]
    out = []
    for line in lines:
        m = re.match(r"^([A-Za-z0-9_.\-]+)(?:\[[^\]]*\])?\s*(?:(==|>=|~=|<=|>|<)\s*([^;,\s]+))?", line)
        if m:
            out.append({"name": m.group(1).lower(), "operator": m.group(2), "version": m.group(3)})
    return out


def check_vulnerabilities(package: str, version: str, ecosystem: str = "PyPI") -> list[dict[str, Any]]:
    """Check one package version against the OSV.dev open-source vulnerability database.

    Args:
        package: Package name, e.g. "jinja2".
        version: Exact version, e.g. "2.11.2".
        ecosystem: OSV ecosystem: "PyPI", "npm", "Go", "Maven", "crates.io", ...
    """
    data = post_json("https://api.osv.dev/v1/query",
                     {"package": {"name": package, "ecosystem": ecosystem}, "version": version})
    out = []
    for v in data.get("vulns", []):
        fixed = sorted({e["fixed"] for a in v.get("affected", []) for r in a.get("ranges", [])
                        for e in r.get("events", []) if "fixed" in e})
        severity = (v.get("database_specific") or {}).get("severity")
        out.append({"id": v["id"], "aliases": v.get("aliases", [])[:3], "summary": v.get("summary"),
                    "severity": severity, "fixed_versions": fixed[:5],
                    "url": f"https://osv.dev/vulnerability/{v['id']}"})
    return out


def search_stackoverflow(query: str, tagged: str = "", limit: int = 5) -> list[dict[str, Any]]:
    """Search Stack Overflow questions (most relevant first) that have accepted answers.

    Args:
        query: Error message or question text.
        tagged: Optional semicolon-separated tags, e.g. "python;pandas".
        limit: Maximum number of questions (1-10).
    """
    data = get_json("https://api.stackexchange.com/2.3/search/advanced", params={
        "q": query, "tagged": tagged or None, "accepted": "True", "order": "desc", "sort": "relevance",
        "site": "stackoverflow", "pagesize": max(1, min(limit, 10)),
    })
    return [{"question_id": q["question_id"], "title": html.unescape(q["title"]), "score": q["score"],
             "answers": q["answer_count"], "accepted_answer_id": q.get("accepted_answer_id"),
             "tags": q.get("tags"), "url": q["link"]} for q in data.get("items", [])]


def get_stackoverflow_answer(answer_id: int, max_chars: int = 4000) -> dict[str, Any]:
    """Fetch the body of a Stack Overflow answer as plain text.

    Args:
        answer_id: Numeric answer id (e.g. accepted_answer_id from search_stackoverflow).
        max_chars: Maximum characters of the answer body.
    """
    data = get_json(f"https://api.stackexchange.com/2.3/answers/{answer_id}",
                    params={"site": "stackoverflow", "filter": "withbody"})
    items = data.get("items") or []
    if not items:
        raise ToolError(f"Answer {answer_id} not found")
    a = items[0]
    body = html.unescape(re.sub(r"<[^>]+>", "", a.get("body", "")))
    return {"answer_id": a["answer_id"], "score": a["score"], "is_accepted": a.get("is_accepted"),
            "body": truncate(body, max_chars)}


def search_hackernews(query: str, limit: int = 10, sort_by_date: bool = False) -> list[dict[str, Any]]:
    """Search Hacker News stories via the Algolia API.

    Args:
        query: Search terms, e.g. "AI agents".
        limit: Maximum number of stories (1-30).
        sort_by_date: True = newest first, False = most relevant first.
    """
    endpoint = "search_by_date" if sort_by_date else "search"
    data = get_json(f"https://hn.algolia.com/api/v1/{endpoint}",
                    params={"query": query, "tags": "story", "hitsPerPage": max(1, min(limit, 30))})
    return [_hn(h) for h in data.get("hits", [])]


def top_hackernews_stories(limit: int = 10) -> list[dict[str, Any]]:
    """Return the stories currently on the Hacker News front page.

    Args:
        limit: Maximum number of stories (1-30).
    """
    data = get_json("https://hn.algolia.com/api/v1/search",
                    params={"tags": "front_page", "hitsPerPage": max(1, min(limit, 30))})
    return [_hn(h) for h in data.get("hits", [])]


def _hn(h: dict[str, Any]) -> dict[str, Any]:
    return {"title": h.get("title"), "url": h.get("url"), "points": h.get("points"),
            "comments": h.get("num_comments"), "author": h.get("author"), "created_at": h.get("created_at"),
            "discussion": f"https://news.ycombinator.com/item?id={h.get('objectID')}"}
