"""Places, weather, earthquakes, public holidays, time zones."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from agentkit.tools._http import ToolError, get_json

_WMO = {0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast", 45: "fog", 48: "rime fog",
        51: "light drizzle", 53: "drizzle", 55: "dense drizzle", 61: "light rain", 63: "rain", 65: "heavy rain",
        66: "freezing rain", 67: "heavy freezing rain", 71: "light snow", 73: "snow", 75: "heavy snow",
        77: "snow grains", 80: "rain showers", 81: "heavy rain showers", 82: "violent rain showers",
        85: "snow showers", 86: "heavy snow showers", 95: "thunderstorm", 96: "thunderstorm with hail",
        99: "severe thunderstorm with hail"}


def geocode_place(name: str, count: int = 3) -> list[dict[str, Any]]:
    """Find coordinates, country and time zone for a city or place name.

    Args:
        name: Place name, e.g. "Chennai" or "Paris".
        count: Maximum number of candidate places (1-10).
    """
    data = get_json("https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": name, "count": max(1, min(count, 10)), "language": "en", "format": "json"})
    results = data.get("results") or []
    if not results:
        raise ToolError(f"No place found named {name!r}")
    return [{"name": r["name"], "country": r.get("country"), "country_code": r.get("country_code"),
             "admin1": r.get("admin1"), "latitude": r["latitude"], "longitude": r["longitude"],
             "timezone": r.get("timezone"), "population": r.get("population")} for r in results]


def get_weather_forecast(latitude: float, longitude: float, days: int = 3) -> dict[str, Any]:
    """Get current conditions and a daily forecast for coordinates (Open-Meteo, metric units).

    Args:
        latitude: Latitude in decimal degrees.
        longitude: Longitude in decimal degrees.
        days: Number of forecast days (1-16).
    """
    data = get_json("https://api.open-meteo.com/v1/forecast", params={
        "latitude": latitude, "longitude": longitude, "timezone": "auto",
        "forecast_days": max(1, min(days, 16)),
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max,uv_index_max",
    })
    cur = data.get("current", {})
    d = data.get("daily", {})
    return {
        "timezone": data.get("timezone"),
        "current": {**{k: cur.get(k) for k in ("time", "temperature_2m", "apparent_temperature",
                                                 "relative_humidity_2m", "precipitation", "wind_speed_10m")},
                    "conditions": _WMO.get(cur.get("weather_code"), "unknown")},
        "daily": [
            {"date": day, "conditions": _WMO.get(d["weather_code"][i], "unknown"),
             "temp_max_c": d["temperature_2m_max"][i], "temp_min_c": d["temperature_2m_min"][i],
             "precipitation_mm": d["precipitation_sum"][i],
             "precipitation_probability": d["precipitation_probability_max"][i],
             "wind_max_kmh": d["wind_speed_10m_max"][i], "uv_index_max": d["uv_index_max"][i]}
            for i, day in enumerate(d.get("time", []))
        ],
    }


def get_weather_for_place(place: str, days: int = 3) -> dict[str, Any]:
    """Geocode a place name and return its current weather and daily forecast.

    Args:
        place: City or place name, e.g. "Bengaluru".
        days: Number of forecast days (1-16).
    """
    top = geocode_place(place, count=1)[0]
    return {"place": top, **get_weather_forecast(top["latitude"], top["longitude"], days)}


def recent_earthquakes(min_magnitude: float = 4.5, days: int = 7, limit: int = 10,
                       latitude: float | None = None, longitude: float | None = None,
                       max_radius_km: float | None = None) -> list[dict[str, Any]]:
    """List recent earthquakes from the USGS catalog, strongest first.

    Args:
        min_magnitude: Minimum magnitude, e.g. 4.5.
        days: Look-back window in days (1-30).
        limit: Maximum number of events (1-50).
        latitude: Optional centre latitude to search around.
        longitude: Optional centre longitude to search around.
        max_radius_km: Optional search radius around the centre point, in km.
    """
    start = (datetime.now(UTC) - timedelta(days=max(1, min(days, 30)))).strftime("%Y-%m-%d")
    params: dict[str, Any] = {"format": "geojson", "starttime": start, "minmagnitude": min_magnitude,
                              "orderby": "magnitude", "limit": max(1, min(limit, 50))}
    if latitude is not None and longitude is not None and max_radius_km:
        params.update(latitude=latitude, longitude=longitude, maxradiuskm=max_radius_km)
    data = get_json("https://earthquake.usgs.gov/fdsnws/event/1/query", params=params)
    return [{"magnitude": f["properties"]["mag"], "place": f["properties"]["place"],
             "time_utc": datetime.fromtimestamp(f["properties"]["time"] / 1000, UTC).isoformat(timespec="minutes"),
             "depth_km": f["geometry"]["coordinates"][2], "tsunami": bool(f["properties"].get("tsunami")),
             "alert": f["properties"].get("alert"), "url": f["properties"]["url"]}
            for f in data.get("features", [])]


def public_holidays(country_code: str, year: int | None = None) -> list[dict[str, Any]]:
    """List official public holidays for a country and year (Nager.Date).

    Args:
        country_code: ISO 3166-1 alpha-2 code, e.g. "US", "IN", "DE".
        year: Calendar year; defaults to the current year.
    """
    year = year or datetime.now(UTC).year
    data = get_json(f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code.upper()}")
    if data is None:
        raise ToolError(f"Nager.Date has no holiday data for country {country_code.upper()!r}")
    return [{"date": h["date"], "name": h["name"], "local_name": h["localName"], "global": h["global"],
             "types": h.get("types")} for h in data]


def current_time(timezone: str = "UTC") -> dict[str, str]:
    """Return the current date and time in an IANA time zone.

    Args:
        timezone: IANA time zone name, e.g. "Asia/Kolkata" or "America/New_York".
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
    except ZoneInfoNotFoundError as exc:
        raise ToolError(f"Unknown time zone {timezone!r}") from exc
    return {"timezone": timezone, "iso": now.isoformat(timespec="seconds"), "weekday": now.strftime("%A")}
