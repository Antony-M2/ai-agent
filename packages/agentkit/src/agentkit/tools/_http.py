"""Shared HTTP client: timeouts, retries with exponential backoff, polite User-Agent."""

from __future__ import annotations

import os
import threading
import time
from functools import lru_cache
from typing import Any
from urllib.parse import urlparse

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

USER_AGENT = "ai-agent-examples/1.0 (+https://github.com/Antony-M2/ai-agent)"


class ToolError(RuntimeError):
    """A tool failed in a way the model should see (bad input, not found, upstream error)."""


@lru_cache(maxsize=1)
def client() -> httpx.Client:
    return httpx.Client(
        timeout=httpx.Timeout(float(os.environ.get("AGENTKIT_HTTP_TIMEOUT", "30"))),
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        follow_redirects=True,
    )


def _retryable(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in (429, 500, 502, 503, 504)
    return isinstance(exc, (httpx.TransportError, httpx.TimeoutException))


# Minimum seconds between requests to the same host (respecting each API's published limits).
HOST_MIN_INTERVAL = {
    "en.wikipedia.org": 1.0,
    "export.arxiv.org": 3.0,  # arXiv asks for one request every 3 seconds
    "api.coingecko.com": 2.0,
    "api.stackexchange.com": 0.5,
    "api.openalex.org": 0.2,
    "api.crossref.org": 0.2,
}
_host_locks: dict[str, threading.Lock] = {}
_host_last: dict[str, float] = {}
_registry_lock = threading.Lock()


def _throttle(url: str) -> threading.Lock:
    host = urlparse(url).hostname or ""
    with _registry_lock:
        lock = _host_locks.setdefault(host, threading.Lock())
    return lock


def _wait_for_retry(retry_state: Any) -> float:
    exc = retry_state.outcome.exception() if retry_state.outcome else None
    if isinstance(exc, httpx.HTTPStatusError) and (after := exc.response.headers.get("retry-after")):
        try:
            return min(float(after), 30.0)
        except ValueError:
            pass
    return wait_exponential(multiplier=2, min=2, max=30)(retry_state)


@retry(retry=retry_if_exception(_retryable), stop=stop_after_attempt(5), wait=_wait_for_retry, reraise=True)
def _request(method: str, url: str, **kwargs: Any) -> httpx.Response:
    host = urlparse(url).hostname or ""
    interval = HOST_MIN_INTERVAL.get(host, 0.0)
    with _throttle(url):  # serialise calls per host so parallel agents stay within rate limits
        if interval:
            wait = _host_last.get(host, 0.0) + interval - time.monotonic()
            if wait > 0:
                time.sleep(wait)
        try:
            response = client().request(method, url, **kwargs)
        finally:
            _host_last[host] = time.monotonic()
    response.raise_for_status()
    return response


def get(url: str, *, params: dict[str, Any] | None = None, headers: dict[str, str] | None = None) -> httpx.Response:
    try:
        return _request("GET", url, params={k: v for k, v in (params or {}).items() if v is not None},
                        headers=headers)
    except httpx.HTTPStatusError as exc:
        raise ToolError(f"{exc.response.status_code} from {exc.request.url.host}: {exc.response.text[:300]}") from exc
    except httpx.HTTPError as exc:
        raise ToolError(f"Request to {url} failed: {exc}") from exc


def get_json(url: str, **kwargs: Any) -> Any:
    """GET and decode JSON; ``None`` for an empty body (e.g. HTTP 204), ``ToolError`` for invalid JSON."""
    response = get(url, **kwargs)
    if not response.content.strip():
        return None
    try:
        return response.json()
    except ValueError as exc:
        raise ToolError(f"{url} returned invalid JSON: {response.text[:200]!r}") from exc


def post_json(url: str, payload: Any, headers: dict[str, str] | None = None) -> Any:
    try:
        return _request("POST", url, json=payload, headers=headers).json()
    except httpx.HTTPStatusError as exc:
        raise ToolError(f"{exc.response.status_code} from {exc.request.url.host}: {exc.response.text[:300]}") from exc
    except httpx.HTTPError as exc:
        raise ToolError(f"Request to {url} failed: {exc}") from exc


def truncate(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[:max_chars] + " …[truncated]"
