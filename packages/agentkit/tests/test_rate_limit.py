"""Unit tests for the rate-limit helpers used by the embedding adapters (offline)."""

import pytest

from agentkit.adapters import common


def test_detects_rate_limit_errors():
    assert common.is_rate_limited(Exception("429 RESOURCE_EXHAUSTED. You exceeded your current quota"))
    assert common.is_rate_limited(Exception("Rate limit reached for requests"))
    assert not common.is_rate_limited(ValueError("400 INVALID_ARGUMENT"))


def test_reads_the_requested_delay():
    assert common.retry_after_seconds(Exception("Please retry in 8.45s.")) == pytest.approx(8.45)
    assert common.retry_after_seconds(Exception("Please retry in 91.5ms.")) == pytest.approx(0.0915)
    assert common.retry_after_seconds(Exception("no hint"), default=7) == 7


def test_retries_only_rate_limits(monkeypatch):
    monkeypatch.setattr(common.time, "sleep", lambda _s: None)
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise Exception("429 Please retry in 1s")
        return "ok"

    assert common.call_with_rate_limit_retry(flaky, what="test") == "ok"
    assert len(calls) == 3

    def broken():
        raise ValueError("400 bad request")

    with pytest.raises(ValueError):
        common.call_with_rate_limit_retry(broken, what="test")


def test_long_waits_are_not_retried(monkeypatch):
    monkeypatch.setattr(common.time, "sleep", lambda _s: pytest.fail("should not wait"))
    daily = Exception("429 RESOURCE_EXHAUSTED per day limit. Please retry in 1h50m20.05s.")
    assert common.retry_after_seconds(daily) == pytest.approx(6620.05)
    assert common.retry_after_seconds(Exception("Please retry in 2m5s")) == 125

    def exhausted():
        raise daily

    with pytest.raises(Exception, match="per day"):
        common.call_with_rate_limit_retry(exhausted, what="test")
