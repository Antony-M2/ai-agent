from datetime import UTC, date, datetime, timedelta

import pytest

from meeting_scheduler import calendar_store as cs
from meeting_scheduler.agent import EXAMPLE, build, run


@pytest.fixture(autouse=True)
def temp_calendar(tmp_path, monkeypatch):
    monkeypatch.setattr(cs, "ICS", tmp_path / "calendar.ics")
    monkeypatch.setattr(cs, "_holidays", lambda countries, years: ({}, []))  # offline


def next_monday() -> date:
    today = datetime.now(UTC).date()
    return today + timedelta(days=7 - today.weekday())


def test_build(dummy_key):
    assert build() is not None


def test_slots_respect_hours_and_conflicts():
    monday = next_monday()
    result = cs.find_free_slots(monday.isoformat(), (monday + timedelta(days=4)).isoformat(), 45,
                                ["Europe/Lisbon", "Asia/Kolkata"], ["PT", "IN"])
    assert result["slots"]
    for slot in result["slots"]:
        start = datetime.fromisoformat(slot["start_utc"])
        assert start.weekday() < 5
        # Lisbon (UTC+0 in winter) and Kolkata (UTC+5:30) overlap 09:00-12:30 UTC; stand-up 09:00-09:15 is busy
        assert start.hour >= 9 and start + timedelta(minutes=45) <= start.replace(hour=12, minute=30)
        assert not (start.hour == 9 and start.minute < 15)


def test_create_event_detects_conflict():
    monday = next_monday()
    standup = datetime.combine(monday, datetime.min.time(), UTC).replace(hour=9)
    assert "error" in cs.create_event("Clash", standup.isoformat(), 30, ["a@example.com"])
    ok = cs.create_event("Sync", standup.replace(hour=13).isoformat(), 30, ["a@example.com"])
    assert ok["created"]
    assert any(e["title"] == "Sync" for e in cs.list_events(monday.isoformat(), monday.isoformat()))


@pytest.mark.llm
def test_run_live():
    assert run(EXAMPLE).strip()
