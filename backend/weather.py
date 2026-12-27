"""Hourly weather lookup across an outing window using Open-Meteo (free, no key)."""

from __future__ import annotations

from typing import Any

import httpx

WMO_CODES = {
    0: "Clear",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate showers",
    82: "Heavy showers",
    95: "Thunderstorm",
}


async def geocode_city(city: str) -> dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
        )
        resp.raise_for_status()
        data = resp.json()
    results = data.get("results") or []
    if not results:
        return None
    r = results[0]
    return {
        "name": r.get("name", city),
        "country": r.get("country", ""),
        "latitude": r["latitude"],
        "longitude": r["longitude"],
        "timezone": r.get("timezone", "auto"),
    }


async def get_weather_window(
    city: str,
    start_hour: int = 8,
    end_hour: int = 20,
    day_offset: int = 0,
) -> dict[str, Any]:
    geo = await geocode_city(city)
    if not geo:
        return {
            "city": city,
            "summary": f"Could not find location '{city}'. Using mild fallback assumptions.",
            "temp_min": 15,
            "temp_max": 20,
            "max_rain_prob": 0,
            "max_wind_kmh": 10,
            "hourly": [],
            "needs_rain_protection": False,
            "temp_swing": 5,
        }

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": geo["latitude"],
                "longitude": geo["longitude"],
                "hourly": "temperature_2m,precipitation_probability,weather_code,wind_speed_10m",
                "timezone": geo["timezone"],
                "forecast_days": max(2, day_offset + 1),
            },
        )
        resp.raise_for_status()
        data = resp.json()

    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    rain_probs = hourly.get("precipitation_probability", [])
    codes = hourly.get("weather_code", [])
    winds = hourly.get("wind_speed_10m", [])

    start_idx = day_offset * 24 + max(0, min(23, start_hour))
    end_idx = day_offset * 24 + max(0, min(23, end_hour))
    if end_idx < start_idx:
        end_idx += 24  # overnight window

    slots = []
    for i in range(start_idx, min(end_idx + 1, len(times))):
        t_str = times[i]
        hour_label = t_str.split("T")[1][:5] if "T" in t_str else t_str
        code = int(codes[i]) if i < len(codes) and codes[i] is not None else 0
        slots.append(
            {
                "time": hour_label,
                "temp_c": round(float(temps[i]), 1) if i < len(temps) and temps[i] is not None else 18.0,
                "rain_prob": int(rain_probs[i]) if i < len(rain_probs) and rain_probs[i] is not None else 0,
                "wind_kmh": round(float(winds[i]), 1) if i < len(winds) and winds[i] is not None else 0.0,
                "condition": WMO_CODES.get(code, "Mixed"),
            }
        )

    if not slots:
        return {
            "city": f"{geo['name']}, {geo['country']}".strip(", "),
            "summary": "No hourly forecast data returned for this window.",
            "temp_min": 15,
            "temp_max": 20,
            "max_rain_prob": 0,
            "max_wind_kmh": 10,
            "hourly": [],
            "needs_rain_protection": False,
            "temp_swing": 5,
        }

    t_min = min(s["temp_c"] for s in slots)
    t_max = max(s["temp_c"] for s in slots)
    max_rain = max(s["rain_prob"] for s in slots)
    max_wind = max(s["wind_kmh"] for s in slots)
    swing = round(t_max - t_min, 1)
    needs_rain = max_rain >= 35

    notes = []
    if swing >= 7:
        notes.append(f"Big temperature swing ({swing}°C) — favor removable layers")
    if needs_rain:
        notes.append(f"Rain chance up to {max_rain}% — consider water-resistant outerwear/shoes")
    if max_wind >= 25:
        notes.append(f"Breezy/windy (up to {max_wind} km/h)")
    if not notes:
        notes.append("Steady conditions across your window")

    city_label = f"{geo['name']}, {geo['country']}".strip(", ")
    summary = f"{city_label}: {t_min}°C to {t_max}°C ({slots[0]['time']}–{slots[-1]['time']}). {'; '.join(notes)}."

    return {
        "city": city_label,
        "summary": summary,
        "temp_min": t_min,
        "temp_max": t_max,
        "max_rain_prob": max_rain,
        "max_wind_kmh": max_wind,
        "temp_swing": swing,
        "needs_rain_protection": needs_rain,
        "hourly": slots,
    }
