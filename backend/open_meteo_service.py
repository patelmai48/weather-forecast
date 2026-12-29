"""Free, no-key Open-Meteo API client for real live weather, forecast, geocoding, and AQI."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import requests

OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def _wmo_to_weather(code: int, is_day: bool = True) -> tuple[str, str, str]:
    """Map WMO weather interpretation code to (condition, description, icon_code)."""
    suffix = "d" if is_day else "n"
    mapping: dict[int, tuple[str, str, str]] = {
        0: ("Clear", "clear sky", "01"),
        1: ("Clear", "mainly clear", "01"),
        2: ("Clouds", "partly cloudy", "02"),
        3: ("Clouds", "overcast", "04"),
        45: ("Mist", "fog", "50"),
        48: ("Mist", "depositing rime fog", "50"),
        51: ("Drizzle", "light drizzle", "09"),
        53: ("Drizzle", "moderate drizzle", "09"),
        55: ("Drizzle", "dense drizzle", "09"),
        56: ("Drizzle", "light freezing drizzle", "09"),
        57: ("Drizzle", "dense freezing drizzle", "09"),
        61: ("Rain", "slight rain", "10"),
        63: ("Rain", "moderate rain", "10"),
        65: ("Rain", "heavy rain", "10"),
        66: ("Rain", "light freezing rain", "13"),
        67: ("Rain", "heavy freezing rain", "13"),
        71: ("Snow", "slight snowfall", "13"),
        73: ("Snow", "moderate snowfall", "13"),
        75: ("Snow", "heavy snowfall", "13"),
        77: ("Snow", "snow grains", "13"),
        80: ("Rain", "slight rain showers", "09"),
        81: ("Rain", "moderate rain showers", "09"),
        82: ("Rain", "violent rain showers", "09"),
        85: ("Snow", "slight snow showers", "13"),
        86: ("Snow", "heavy snow showers", "13"),
        95: ("Thunderstorm", "thunderstorm", "11"),
        96: ("Thunderstorm", "thunderstorm with hail", "11"),
        99: ("Thunderstorm", "thunderstorm with heavy hail", "11"),
    }
    condition, description, icon_base = mapping.get(int(code), ("Clear", "clear sky", "01"))
    return condition, description, f"{icon_base}{suffix}"


def _c_to_f(temp_c: float) -> float:
    return round(temp_c * 9 / 5 + 32, 1)


def _temp_val(temp_c: float | None, units: str) -> float:
    val = 0.0 if temp_c is None else float(temp_c)
    return _c_to_f(val) if units == "imperial" else round(val, 1)


def _wind_val(speed_ms: float | None, units: str) -> float:
    val = 0.0 if speed_ms is None else float(speed_ms)
    return round(val * 2.23694, 1) if units == "imperial" else round(val, 1)


def _european_aqi_to_scale(eaqi: float | None) -> tuple[int, str] | tuple[None, None]:
    if eaqi is None:
        return None, None
    val = float(eaqi)
    if val <= 20:
        return 1, "Good"
    if val <= 40:
        return 2, "Fair"
    if val <= 60:
        return 3, "Moderate"
    if val <= 80:
        return 4, "Poor"
    return 5, "Very Poor"


def search_cities(query: str, limit: int = 6) -> list[dict[str, Any]]:
    resp = requests.get(
        OPEN_METEO_GEO_URL,
        params={"name": query, "count": limit, "language": "en", "format": "json"},
        timeout=8,
    )
    resp.raise_for_status()
    raw = resp.json().get("results") or []
    return [
        {
            "name": item.get("name", ""),
            "country": item.get("country_code", ""),
            "state": item.get("admin1", ""),
            "lat": item.get("latitude"),
            "lon": item.get("longitude"),
        }
        for item in raw
        if item.get("latitude") is not None and item.get("longitude") is not None
    ]


def _fetch_air_quality(lat: float, lon: float) -> dict[str, Any] | None:
    try:
        resp = requests.get(
            OPEN_METEO_AQI_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "european_aqi,pm10,pm2_5,ozone,nitrogen_dioxide",
                "timezone": "auto",
            },
            timeout=6,
        )
        if not resp.ok:
            return None
        current = (resp.json() or {}).get("current") or {}
        idx, label = _european_aqi_to_scale(current.get("european_aqi"))
        if idx is None or label is None:
            return None
        return {
            "index": idx,
            "label": label,
            "pm2_5": round(float(current.get("pm2_5") or 0.0), 1),
            "pm10": round(float(current.get("pm10") or 0.0), 1),
            "o3": round(float(current.get("ozone") or 0.0), 1),
            "no2": round(float(current.get("nitrogen_dioxide") or 0.0), 1),
        }
    except requests.RequestException:
        return None


def fetch_weather_by_coords(
    lat: float,
    lon: float,
    units: str = "metric",
    city_name: str = "",
    country: str = "",
) -> dict[str, Any]:
    resp = requests.get(
        OPEN_METEO_FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,"
                "weather_code,cloud_cover,surface_pressure,wind_speed_10m,wind_direction_10m,visibility"
            ),
            "hourly": (
                "temperature_2m,apparent_temperature,relative_humidity_2m,"
                "precipitation_probability,weather_code,wind_speed_10m,uv_index,is_day"
            ),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,"
                "uv_index_max,precipitation_probability_max,wind_speed_10m_max"
            ),
            "wind_speed_unit": "ms",
            "timeformat": "unixtime",
            "timezone": "auto",
            "forecast_days": 6,
        },
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()

    tz_offset = int(data.get("utc_offset_seconds", 0))
    tz = timezone(timedelta(seconds=tz_offset))
    curr = data.get("current") or {}
    hourly_raw = data.get("hourly") or {}
    daily_raw = data.get("daily") or {}

    now_epoch = int(curr.get("time", datetime.now(timezone.utc).timestamp()))
    is_day = bool(curr.get("is_day", 1))
    condition, description, icon = _wmo_to_weather(curr.get("weather_code", 0), is_day=is_day)

    # Current UV index from nearest hourly slot
    h_times = hourly_raw.get("time") or []
    h_uvs = hourly_raw.get("uv_index") or []
    h_hums = hourly_raw.get("relative_humidity_2m") or []
    current_uv = 0.0
    if h_times and h_uvs:
        nearest_idx = min(range(len(h_times)), key=lambda i: abs(h_times[i] - now_epoch))
        if nearest_idx < len(h_uvs) and h_uvs[nearest_idx] is not None:
            current_uv = round(float(h_uvs[nearest_idx]), 1)

    # Build next 24h (8 x 3-hour intervals)
    h_temps = hourly_raw.get("temperature_2m") or []
    h_feels = hourly_raw.get("apparent_temperature") or []
    h_pops = hourly_raw.get("precipitation_probability") or []
    h_codes = hourly_raw.get("weather_code") or []
    h_winds = hourly_raw.get("wind_speed_10m") or []
    h_is_day = hourly_raw.get("is_day") or []

    future_indices = [i for i, t in enumerate(h_times) if t >= now_epoch]
    hourly_out: list[dict[str, Any]] = []
    for i in future_indices[::3][:8]:
        dt_local = datetime.fromtimestamp(h_times[i], tz=tz)
        slot_day = bool(h_is_day[i]) if i < len(h_is_day) else (6 <= dt_local.hour < 19)
        s_cond, s_desc, s_icon = _wmo_to_weather(
            h_codes[i] if i < len(h_codes) else 0,
            is_day=slot_day,
        )
        hourly_out.append(
            {
                "dt": int(h_times[i]),
                "time_label": dt_local.strftime("%H:%M"),
                "date_label": dt_local.strftime("%a"),
                "temp": _temp_val(h_temps[i] if i < len(h_temps) else None, units),
                "feels_like": _temp_val(h_feels[i] if i < len(h_feels) else None, units),
                "humidity": int(h_hums[i]) if i < len(h_hums) and h_hums[i] is not None else 0,
                "wind_speed": _wind_val(h_winds[i] if i < len(h_winds) else None, units),
                "pop": int(h_pops[i]) if i < len(h_pops) and h_pops[i] is not None else 0,
                "condition": s_cond,
                "description": s_desc,
                "icon": s_icon,
            }
        )

    # Group hourly humidities by local date for daily averages
    daily_humidity_map: dict[str, list[int]] = {}
    for i, t in enumerate(h_times):
        if i < len(h_hums) and h_hums[i] is not None:
            d_key = datetime.fromtimestamp(t, tz=tz).strftime("%Y-%m-%d")
            daily_humidity_map.setdefault(d_key, []).append(int(h_hums[i]))

    # Daily arrays
    d_times = daily_raw.get("time") or []
    d_codes = daily_raw.get("weather_code") or []
    d_max = daily_raw.get("temperature_2m_max") or []
    d_min = daily_raw.get("temperature_2m_min") or []
    d_sunrise = daily_raw.get("sunrise") or []
    d_sunset = daily_raw.get("sunset") or []
    d_pop = daily_raw.get("precipitation_probability_max") or []
    d_wind = daily_raw.get("wind_speed_10m_max") or []

    today_min = d_min[0] if d_min else curr.get("temperature_2m")
    today_max = d_max[0] if d_max else curr.get("temperature_2m")
    today_sunrise = int(d_sunrise[0]) if d_sunrise and d_sunrise[0] else None
    today_sunset = int(d_sunset[0]) if d_sunset and d_sunset[0] else None

    forecast_out: list[dict[str, Any]] = []
    # Use the next 5 days (skip index 0 = today when 6 days are returned)
    start_idx = 1 if len(d_times) >= 6 else 0
    for i in range(start_idx, min(len(d_times), start_idx + 5)):
        dt_local = datetime.fromtimestamp(d_times[i], tz=tz)
        d_key = dt_local.strftime("%Y-%m-%d")
        f_cond, f_desc, f_icon = _wmo_to_weather(d_codes[i] if i < len(d_codes) else 0, is_day=True)
        low_c = d_min[i] if i < len(d_min) and d_min[i] is not None else 0.0
        high_c = d_max[i] if i < len(d_max) and d_max[i] is not None else low_c
        hum_list = daily_humidity_map.get(d_key) or []
        avg_hum = round(sum(hum_list) / len(hum_list)) if hum_list else int(curr.get("relative_humidity_2m") or 0)
        forecast_out.append(
            {
                "date": d_key,
                "day_name": dt_local.strftime("%A"),
                "day_short": dt_local.strftime("%a"),
                "date_short": dt_local.strftime("%b %d"),
                "temp_min": _temp_val(low_c, units),
                "temp_max": _temp_val(high_c, units),
                "avg_temp": _temp_val((float(low_c) + float(high_c)) / 2, units),
                "humidity": avg_hum,
                "wind_speed": _wind_val(d_wind[i] if i < len(d_wind) else None, units),
                "pop": int(d_pop[i]) if i < len(d_pop) and d_pop[i] is not None else 0,
                "condition": f_cond,
                "description": f_desc,
                "icon": f_icon,
            }
        )

    air_quality = _fetch_air_quality(lat, lon)
    visibility_m = curr.get("visibility")
    if visibility_m is None:
        visibility_m = 10000

    return {
        "city": city_name or f"{lat:.2f}, {lon:.2f}",
        "country": country,
        "coordinates": {"lat": round(lat, 4), "lon": round(lon, 4)},
        "current": {
            "temp": _temp_val(curr.get("temperature_2m"), units),
            "feels_like": _temp_val(curr.get("apparent_temperature"), units),
            "temp_min": _temp_val(today_min, units),
            "temp_max": _temp_val(today_max, units),
            "humidity": int(curr.get("relative_humidity_2m") or 0),
            "pressure": round(float(curr.get("surface_pressure") or 1013)),
            "wind_speed": _wind_val(curr.get("wind_speed_10m"), units),
            "wind_deg": int(curr.get("wind_direction_10m") or 0),
            "visibility": int(visibility_m),
            "clouds": int(curr.get("cloud_cover") or 0),
            "uv_index": current_uv,
            "condition": condition,
            "description": description,
            "icon": icon,
            "sunrise": today_sunrise,
            "sunset": today_sunset,
            "dt": now_epoch,
            "timezone": tz_offset,
        },
        "air_quality": air_quality,
        "hourly": hourly_out,
        "forecast": forecast_out,
        "units": units,
        "source": "open-meteo",
        "cached": False,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }
