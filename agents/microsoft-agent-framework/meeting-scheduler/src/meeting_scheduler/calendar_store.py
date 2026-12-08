"""A local iCalendar (.ics) calendar: list events, find slots that suit every attendee, create events.

The organiser's calendar lives in ``.data/calendar.ics`` (or ``SCHEDULER_ICS``); it is seeded with a few
recurring meetings on first use so conflicts are realistic. All times are stored in UTC.
"""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event

from agentkit import env
from agentkit.tools import ToolError, public_holidays

ICS = Path(env("SCHEDULER_ICS") or Path(__file__).resolve().parents[2] / ".data" / "calendar.ics")
WORK_START, WORK_END = time(9, 0), time(18, 0)
STEP = timedelta(minutes=30)


def organiser_tz() -> str:
    return env("SCHEDULER_TZ", "UTC")


def _seed() -> Calendar:
    cal = Calendar()
    cal.add("prodid", "-//ai-agent examples//meeting-scheduler//EN")
    cal.add("version", "2.0")
    today = datetime.now(UTC).date()
    monday = today - timedelta(days=today.weekday())
    for week in range(4):
        for weekday in range(5):
            day = monday + timedelta(weeks=week, days=weekday)
            _add(cal, "Team stand-up", datetime.combine(day, time(9, 0), UTC), 15, [])
        tuesday, wednesday = monday + timedelta(weeks=week, days=1), monday + timedelta(weeks=week, days=2)
        _add(cal, "Customer demo", datetime.combine(tuesday, time(10, 0), UTC), 60, ["customer@example.com"])
        _add(cal, "1:1 with manager", datetime.combine(wednesday, time(11, 0), UTC), 30, [])
    return cal


def _add(cal: Calendar, title: str, start: datetime, minutes: int, attendees: list[str],
         description: str = "") -> Event:
    event = Event()
    event.add("uid", f"{uuid.uuid4()}@ai-agent")
    event.add("summary", title)
    event.add("dtstart", start)
    event.add("dtend", start + timedelta(minutes=minutes))
    event.add("dtstamp", datetime.now(UTC))
    if description:
        event.add("description", description)
    for attendee in attendees:
        event.add("attendee", f"mailto:{attendee}" if "@" in attendee else attendee)
    cal.add_component(event)
    return event


def load() -> Calendar:
    if not ICS.exists():
        save(_seed())
    return Calendar.from_ical(ICS.read_bytes())


def save(cal: Calendar) -> None:
    ICS.parent.mkdir(parents=True, exist_ok=True)
    ICS.write_bytes(cal.to_ical())


def _events(cal: Calendar) -> list[tuple[datetime, datetime, str]]:
    out = []
    for ev in cal.walk("VEVENT"):
        start, end = ev.decoded("dtstart"), ev.decoded("dtend")
        out.append((start.astimezone(UTC), end.astimezone(UTC), str(ev.get("summary"))))
    return sorted(out)


def list_events(start_date: str, end_date: str) -> list[dict[str, str]]:
    """List calendar events between two dates (inclusive), times in UTC and the organiser's timezone.

    Args:
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD.
    """
    lo = datetime.combine(date.fromisoformat(start_date), time.min, UTC)
    hi = datetime.combine(date.fromisoformat(end_date), time.max, UTC)
    tz = ZoneInfo(organiser_tz())
    return [{"title": title, "start_utc": s.isoformat(), "end_utc": e.isoformat(),
             "start_local": s.astimezone(tz).strftime("%a %Y-%m-%d %H:%M %Z")}
            for s, e, title in _events(load()) if lo <= s <= hi]


def _holidays(country_codes: list[str], years: set[int]) -> tuple[dict[date, list[str]], list[str]]:
    """Holidays by date for the countries, plus the countries Nager.Date has no data for."""
    out: dict[date, list[str]] = {}
    missing: list[str] = []
    for code in sorted({c.upper() for c in country_codes if c}):
        for year in sorted(years):
            try:
                for h in public_holidays(code, year):
                    out.setdefault(date.fromisoformat(h["date"]), []).append(f"{h['name']} ({code})")
            except ToolError:
                if code not in missing:
                    missing.append(code)
    return out, missing


def find_free_slots(start_date: str, end_date: str, duration_minutes: int, attendee_timezones: list[str],
                    attendee_countries: list[str], max_slots: int = 8) -> dict[str, Any]:
    """Find meeting slots inside everyone's working hours (09:00-18:00 local), on weekdays, avoiding public
    holidays in the attendees' countries and conflicts in the organiser's calendar.

    Args:
        start_date: First day to consider, YYYY-MM-DD.
        end_date: Last day to consider, YYYY-MM-DD.
        duration_minutes: Meeting length in minutes.
        attendee_timezones: IANA timezones of the attendees, e.g. ["Europe/Lisbon", "Asia/Kolkata"].
        attendee_countries: ISO 3166 alpha-2 country codes of the attendees, e.g. ["PT", "IN"].
        max_slots: Maximum number of slots to return.
    """
    zones = [ZoneInfo(z) for z in {*attendee_timezones, organiser_tz()}]
    first, last = date.fromisoformat(start_date), date.fromisoformat(end_date)
    holidays, no_data = _holidays(attendee_countries, {first.year, last.year})
    busy = _events(load())
    length = timedelta(minutes=duration_minutes)
    slots, skipped = [], {}
    day = first
    while day <= last and len(slots) < max_slots:
        if day.weekday() >= 5:
            day += timedelta(days=1)
            continue
        if day in holidays:
            skipped[day.isoformat()] = holidays[day]
            day += timedelta(days=1)
            continue
        cursor = datetime.combine(day, time(0, 0), UTC)
        while cursor.date() == day and len(slots) < max_slots:
            end = cursor + length
            in_hours = all(cursor.astimezone(z).time() >= WORK_START and end.astimezone(z).time() <= WORK_END
                           and cursor.astimezone(z).date() == end.astimezone(z).date() for z in zones)
            free = not any(s < end and cursor < e for s, e, _ in busy)
            if in_hours and free:
                slots.append({"start_utc": cursor.isoformat(), "local_times": {
                    z.key: cursor.astimezone(z).strftime("%a %H:%M") for z in zones}})
                cursor = end
            else:
                cursor += STEP
        day += timedelta(days=1)
    result = {"slots": slots, "skipped_holidays": skipped,
              "note": "Weekends, holidays, calendar conflicts and out-of-hours times were excluded."}
    if no_data:
        result["holiday_data_unavailable_for"] = no_data
    return result


def create_event(title: str, start_utc: str, duration_minutes: int, attendees: list[str],
                 description: str = "") -> dict[str, Any]:
    """Create a calendar event after checking it does not overlap an existing event.

    Args:
        title: Meeting title.
        start_utc: Start time in ISO 8601, UTC (e.g. "2026-12-15T10:30:00+00:00").
        duration_minutes: Length in minutes.
        attendees: Attendee names or emails.
        description: Agenda / notes.
    """
    start = datetime.fromisoformat(start_utc)
    start = start.replace(tzinfo=UTC) if start.tzinfo is None else start.astimezone(UTC)
    end = start + timedelta(minutes=duration_minutes)
    cal = load()
    if clash := [t for s, e, t in _events(cal) if s < end and start < e]:
        return {"error": f"Conflicts with: {', '.join(clash)}. Pick another slot."}
    event = _add(cal, title, start, duration_minutes, attendees, description)
    save(cal)
    return {"created": True, "uid": str(event["uid"]), "title": title, "start_utc": start.isoformat(),
            "end_utc": end.isoformat(), "calendar_file": str(ICS)}
