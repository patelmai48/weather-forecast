"""OpenWeather API client with response normalization, TTL caching, and optional demo mode."""

from __future__ import annotations

import difflib
import hashlib
import os
import threading
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

import requests

from india_cities import CITY_ALIASES, INDIA_CITIES
import open_meteo_service

OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"
OPENWEATHER_GEO_URL = "https://api.openweathermap.org/geo/1.0"


class WeatherServiceError(Exception):
    """Structured exception raised for upstream weather API failures."""

    def __init__(self, message: str, status_code: int = 500, code: str = "WEATHER_ERROR"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class TTLCache:
    """Thread-safe in-memory TTL cache."""

    def __init__(self, default_ttl: int = 600):
        self.default_ttl = default_ttl
        self._store: dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Any | None:
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, value = entry
            if time.monotonic() > expires_at:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        ttl_seconds = self.default_ttl if ttl is None else ttl
        with self._lock:
            if len(self._store) > 256:
                now = time.monotonic()
                expired = [k for k, (exp, _) in self._store.items() if now > exp]
                for k in expired:
                    del self._store[k]
            self._store[key] = (time.monotonic() + ttl_seconds, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


_cache = TTLCache(default_ttl=int(os.environ.get("CACHE_TTL_SECONDS", "600")))


def clear_cache() -> None:
    _cache.clear()


def _get_api_key() -> str:
    return (os.environ.get("OPENWEATHER_API_KEY") or "").strip()


def _demo_fallback_enabled() -> bool:
    return (os.environ.get("ENABLE_DEMO_FALLBACK", "true") or "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _open_meteo_enabled() -> bool:
    return (os.environ.get("ENABLE_OPEN_METEO", "true") or "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def get_service_mode() -> str:
    if _get_api_key() or _open_meteo_enabled():
        return "live"
    return "demo" if _demo_fallback_enabled() else "unconfigured"


# Curated city profiles for demo mode & offline autocomplete
DEMO_CITIES: dict[str, dict[str, Any]] = {
    "london": {
        "name": "London", "country": "GB", "state": "England",
        "lat": 51.5074, "lon": -0.1278, "tz": 0,
        "base_c": 13.5, "humidity": 76, "wind_ms": 5.4, "pressure": 1012,
        "condition": "Clouds", "description": "scattered clouds", "icon": "03d",
        "clouds": 62, "visibility": 9000,
    },
    "new york": {
        "name": "New York", "country": "US", "state": "New York",
        "lat": 40.7128, "lon": -74.0060, "tz": -18000,
        "base_c": 9.2, "humidity": 58, "wind_ms": 4.8, "pressure": 1019,
        "condition": "Clear", "description": "clear sky", "icon": "01d",
        "clouds": 8, "visibility": 10000,
    },
    "tokyo": {
        "name": "Tokyo", "country": "JP", "state": "Tokyo",
        "lat": 35.6762, "lon": 139.6503, "tz": 32400,
        "base_c": 16.4, "humidity": 61, "wind_ms": 3.6, "pressure": 1021,
        "condition": "Clear", "description": "few clouds", "icon": "02d",
        "clouds": 20, "visibility": 10000,
    },
    "mumbai": {
        "name": "Mumbai", "country": "IN", "state": "Maharashtra",
        "lat": 19.0760, "lon": 72.8777, "tz": 19800,
        "base_c": 29.8, "humidity": 74, "wind_ms": 4.2, "pressure": 1009,
        "condition": "Haze", "description": "warm coastal haze", "icon": "50d",
        "clouds": 28, "visibility": 6500,
    },
    "paris": {
        "name": "Paris", "country": "FR", "state": "Île-de-France",
        "lat": 48.8566, "lon": 2.3522, "tz": 3600,
        "base_c": 11.8, "humidity": 81, "wind_ms": 3.9, "pressure": 1014,
        "condition": "Rain", "description": "light rain", "icon": "10d",
        "clouds": 84, "visibility": 7800,
    },
    "sydney": {
        "name": "Sydney", "country": "AU", "state": "New South Wales",
        "lat": -33.8688, "lon": 151.2093, "tz": 39600,
        "base_c": 24.6, "humidity": 55, "wind_ms": 6.1, "pressure": 1017,
        "condition": "Clear", "description": "clear sky", "icon": "01d",
        "clouds": 10, "visibility": 10000,
    },
    "bengaluru": {
        "name": "Bengaluru", "country": "IN", "state": "Karnataka",
        "lat": 12.9716, "lon": 77.5946, "tz": 19800,
        "base_c": 24.1, "humidity": 64, "wind_ms": 3.1, "pressure": 1013,
        "condition": "Clouds", "description": "partly cloudy", "icon": "02d",
        "clouds": 40, "visibility": 9500,
    },
    "san francisco": {
        "name": "San Francisco", "country": "US", "state": "California",
        "lat": 37.7749, "lon": -122.4194, "tz": -28800,
        "base_c": 15.2, "humidity": 72, "wind_ms": 5.9, "pressure": 1016,
        "condition": "Clouds", "description": "coastal fog & clouds", "icon": "04d",
        "clouds": 68, "visibility": 8200,
    },
    "singapore": {
        "name": "Singapore", "country": "SG", "state": "Singapore",
        "lat": 1.3521, "lon": 103.8198, "tz": 28800,
        "base_c": 30.4, "humidity": 82, "wind_ms": 2.9, "pressure": 1008,
        "condition": "Thunderstorm", "description": "passing thunderstorm", "icon": "11d",
        "clouds": 78, "visibility": 7000,
    },
    "dubai": {
        "name": "Dubai", "country": "AE", "state": "Dubai",
        "lat": 25.2048, "lon": 55.2708, "tz": 14400,
        "base_c": 28.5, "humidity": 42, "wind_ms": 4.4, "pressure": 1015,
        "condition": "Clear", "description": "sunny and clear", "icon": "01d",
        "clouds": 2, "visibility": 10000,
    },
    "toronto": {
        "name": "Toronto", "country": "CA", "state": "Ontario",
        "lat": 43.6532, "lon": -79.3832, "tz": -18000,
        "base_c": -1.4, "humidity": 70, "wind_ms": 6.4, "pressure": 1022,
        "condition": "Snow", "description": "light snow", "icon": "13d",
        "clouds": 88, "visibility": 5000,
    },
    "berlin": {
        "name": "Berlin", "country": "DE", "state": "Berlin",
        "lat": 52.5200, "lon": 13.4050, "tz": 3600,
        "base_c": 7.6, "humidity": 79, "wind_ms": 4.7, "pressure": 1011,
        "condition": "Clouds", "description": "overcast clouds", "icon": "04d",
        "clouds": 90, "visibility": 8500,
    },
    "delhi": {
        "name": "Delhi", "country": "IN", "state": "Delhi",
        "lat": 28.6139, "lon": 77.2090, "tz": 19800,
        "base_c": 21.3, "humidity": 48, "wind_ms": 2.7, "pressure": 1016,
        "condition": "Clear", "description": "mild hazy sun", "icon": "01d",
        "clouds": 12, "visibility": 6000,
    },
    "reykjavik": {
        "name": "Reykjavik", "country": "IS", "state": "Capital Region",
        "lat": 64.1466, "lon": -21.9426, "tz": 0,
        "base_c": 1.2, "humidity": 78, "wind_ms": 8.2, "pressure": 998,
        "condition": "Snow", "description": "light sleet and snow", "icon": "13d",
        "clouds": 85, "visibility": 6000,
    },
}

# Merge full directory of Indian cities & towns without overriding core entries
for _city_key, _city_profile in INDIA_CITIES.items():
    DEMO_CITIES.setdefault(_city_key, _city_profile)

_DEMO_CONDITION_CYCLE = [
    ("Clear", "clear sky", "01d", 0.05),
    ("Clouds", "few clouds", "02d", 0.12),
    ("Clouds", "scattered clouds", "03d", 0.25),
    ("Rain", "light rain", "10d", 0.68),
    ("Clouds", "broken clouds", "04d", 0.30),
    ("Clear", "sunny intervals", "02d", 0.10),
]


def _c_to_f(temp_c: float) -> float:
    return round(temp_c * 9 / 5 + 32, 1)


def _ms_to_mph(wind_ms: float) -> float:
    return round(wind_ms * 2.23694, 1)


def _temp_value(temp_c: float, units: str) -> float:
    return _c_to_f(temp_c) if units == "imperial" else round(temp_c, 1)


def _wind_value(wind_ms: float, units: str) -> float:
    return _ms_to_mph(wind_ms) if units == "imperial" else round(wind_ms, 1)


def _summarize_forecast(
    forecast_list: list[dict[str, Any]],
    tz_offset: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Process OpenWeather 3-hour forecast entries into hourly (next 24h) and 5-day summaries."""
    tz = timezone(timedelta(seconds=tz_offset))
    now_local = datetime.now(tz)
    today_key = now_local.strftime("%Y-%m-%d")

    hourly: list[dict[str, Any]] = []
    for item in forecast_list[:8]:
        dt_local = datetime.fromtimestamp(item["dt"], tz=tz)
        weather = (item.get("weather") or [{}])[0]
        hourly.append(
            {
                "dt": item["dt"],
                "time_label": dt_local.strftime("%H:%M"),
                "date_label": dt_local.strftime("%a"),
                "temp": round(item["main"]["temp"], 1),
                "feels_like": round(item["main"].get("feels_like", item["main"]["temp"]), 1),
                "humidity": item["main"].get("humidity", 0),
                "wind_speed": round((item.get("wind") or {}).get("speed", 0), 1),
                "pop": round(item.get("pop", 0) * 100),
                "condition": weather.get("main", "Clear"),
                "description": weather.get("description", ""),
                "icon": weather.get("icon", "01d"),
            }
        )

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in forecast_list:
        dt_local = datetime.fromtimestamp(item["dt"], tz=tz)
        grouped[dt_local.strftime("%Y-%m-%d")].append(item)

    sorted_days = sorted(grouped.keys())
    # Prefer the next 5 distinct days (skip partial today if we have 5 upcoming days)
    future_days = [d for d in sorted_days if d != today_key]
    selected_days = future_days[:5] if len(future_days) >= 5 else sorted_days[:5]

    daily: list[dict[str, Any]] = []
    for day_key in selected_days:
        items = grouped[day_key]
        temps_min = [entry["main"]["temp_min"] for entry in items]
        temps_max = [entry["main"]["temp_max"] for entry in items]
        temps_all = [entry["main"]["temp"] for entry in items]
        humidities = [entry["main"].get("humidity", 0) for entry in items]
        winds = [(entry.get("wind") or {}).get("speed", 0) for entry in items]
        pops = [entry.get("pop", 0) for entry in items]

        # Pick representative slot closest to midday (12:00 local)
        midday_item = min(
            items,
            key=lambda e: abs(datetime.fromtimestamp(e["dt"], tz=tz).hour - 12),
        )
        weather_counts = Counter(
            ((e.get("weather") or [{}])[0].get("main", "Clear")) for e in items
        )
        dominant_condition = weather_counts.most_common(1)[0][0]
        mid_weather = (midday_item.get("weather") or [{}])[0]

        dt_obj = datetime.strptime(day_key, "%Y-%m-%d")
        is_today = day_key == today_key
        daily.append(
            {
                "date": day_key,
                "day_name": "Today" if is_today else dt_obj.strftime("%A"),
                "day_short": "Today" if is_today else dt_obj.strftime("%a"),
                "date_short": dt_obj.strftime("%b %d"),
                "temp_min": round(min(temps_min), 1),
                "temp_max": round(max(temps_max), 1),
                "avg_temp": round(sum(temps_all) / len(temps_all), 1),
                "humidity": round(sum(humidities) / len(humidities)),
                "wind_speed": round(sum(winds) / len(winds), 1),
                "pop": round(max(pops) * 100),
                "condition": dominant_condition,
                "description": mid_weather.get("description", dominant_condition.lower()),
                "icon": mid_weather.get("icon", "01d"),
            }
        )

    return hourly, daily


def _estimate_uv_index(
    lat: float | None,
    clouds: int,
    condition: str,
    local_hour: int,
    seed: int = 0,
) -> float:
    """Estimate a realistic UV index (0–11+) from latitude, solar hour, and cloud cover."""
    if local_hour < 6 or local_hour >= 19:
        return 0.0
    # Solar elevation factor peaking around 12:30 local time
    solar = max(0.0, 1.0 - abs(local_hour - 12.5) / 6.5)
    abs_lat = abs(lat) if lat is not None else 25.0
    lat_factor = max(0.45, 1.0 - max(0.0, abs_lat - 10.0) / 85.0)
    cloud_factor = max(0.35, 1.0 - (clouds / 100.0) * 0.55)
    cond_factor = 0.65 if condition in {"Rain", "Thunderstorm", "Snow"} else 1.0
    jitter = ((seed % 7) - 3) * 0.15
    return round(max(0.0, min(11.5, 10.5 * solar * lat_factor * cloud_factor * cond_factor + jitter)), 1)


def _aqi_label(aqi_1_to_5: int) -> str:
    return {
        1: "Good",
        2: "Fair",
        3: "Moderate",
        4: "Poor",
        5: "Very Poor",
    }.get(aqi_1_to_5, "Moderate")


def _estimate_air_quality(profile: dict[str, Any], seed: int) -> dict[str, Any]:
    """Generate a realistic local AQI + pollutant breakdown based on city profile."""
    name_l = profile["name"].lower()
    cond = profile["condition"]
    if name_l in {"delhi", "new delhi", "gurugram", "noida", "ghaziabad", "faridabad", "kanpur", "lucknow", "patna"}:
        aqi_index, pm2_5, pm10, o3, no2 = 4, 88.0, 152.0, 56.0, 48.0
    elif name_l in {"mumbai", "kolkata", "ahmedabad", "surat", "hyderabad", "chennai", "pune", "jaipur", "nagpur"} or cond == "Haze":
        aqi_index, pm2_5, pm10, o3, no2 = 3, 42.0, 84.0, 62.0, 34.0
    elif profile["visibility"] >= 9500 and profile["humidity"] <= 65:
        aqi_index, pm2_5, pm10, o3, no2 = 1, 9.5, 18.0, 44.0, 11.0
    elif cond in {"Rain", "Snow"}:
        aqi_index, pm2_5, pm10, o3, no2 = 1, 11.0, 21.0, 38.0, 14.0
    else:
        aqi_index, pm2_5, pm10, o3, no2 = 2, 22.0, 46.0, 51.0, 24.0

    pm2_5 = round(max(4.0, pm2_5 + ((seed % 11) - 5) * 1.4), 1)
    pm10 = round(max(8.0, pm10 + ((seed % 13) - 6) * 2.1), 1)
    o3 = round(max(20.0, o3 + ((seed % 9) - 4) * 1.8), 1)
    no2 = round(max(5.0, no2 + ((seed % 7) - 3) * 1.3), 1)

    return {
        "index": aqi_index,
        "label": _aqi_label(aqi_index),
        "pm2_5": pm2_5,
        "pm10": pm10,
        "o3": o3,
        "no2": no2,
    }


def _normalize_air_pollution(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    if not raw:
        return None
    entry = ((raw.get("list") or [{}])[0]) or {}
    main = entry.get("main") or {}
    comp = entry.get("components") or {}
    aqi_index = int(main.get("aqi", 0))
    if aqi_index not in {1, 2, 3, 4, 5}:
        return None
    return {
        "index": aqi_index,
        "label": _aqi_label(aqi_index),
        "pm2_5": round(float(comp.get("pm2_5", 0.0)), 1),
        "pm10": round(float(comp.get("pm10", 0.0)), 1),
        "o3": round(float(comp.get("o3", 0.0)), 1),
        "no2": round(float(comp.get("no2", 0.0)), 1),
    }


def _normalize_openweather_response(
    current_data: dict[str, Any],
    forecast_data: dict[str, Any],
    units: str,
    cached: bool = False,
    air_pollution_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    tz_offset = int(current_data.get("timezone", 0))
    weather_info = (current_data.get("weather") or [{}])[0]
    main = current_data.get("main") or {}
    wind = current_data.get("wind") or {}
    sys_info = current_data.get("sys") or {}
    coord = current_data.get("coord") or {}
    clouds = current_data.get("clouds") or {}

    hourly, forecast = _summarize_forecast(forecast_data.get("list") or [], tz_offset)
    local_hour = datetime.fromtimestamp(
        current_data.get("dt", int(time.time())),
        tz=timezone(timedelta(seconds=tz_offset)),
    ).hour
    uv_index = _estimate_uv_index(
        coord.get("lat"),
        int(clouds.get("all", 0)),
        weather_info.get("main", "Clear"),
        local_hour,
    )
    air_quality = _normalize_air_pollution(air_pollution_data)

    return {
        "city": current_data.get("name", ""),
        "country": sys_info.get("country", ""),
        "coordinates": {
            "lat": coord.get("lat"),
            "lon": coord.get("lon"),
        },
        "current": {
            "temp": round(main.get("temp", 0), 1),
            "feels_like": round(main.get("feels_like", main.get("temp", 0)), 1),
            "temp_min": round(main.get("temp_min", main.get("temp", 0)), 1),
            "temp_max": round(main.get("temp_max", main.get("temp", 0)), 1),
            "humidity": main.get("humidity", 0),
            "pressure": main.get("pressure", 0),
            "wind_speed": round(wind.get("speed", 0), 1),
            "wind_deg": wind.get("deg", 0),
            "visibility": current_data.get("visibility", 10000),
            "clouds": clouds.get("all", 0),
            "uv_index": uv_index,
            "condition": weather_info.get("main", "Clear"),
            "description": weather_info.get("description", ""),
            "icon": weather_info.get("icon", "01d"),
            "sunrise": sys_info.get("sunrise"),
            "sunset": sys_info.get("sunset"),
            "dt": current_data.get("dt"),
            "timezone": tz_offset,
        },
        "air_quality": air_quality,
        "hourly": hourly,
        "forecast": forecast,
        "units": units,
        "source": "openweather",
        "cached": cached,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }


def _build_demo_weather(city_query: str, units: str) -> dict[str, Any]:
    key = city_query.strip().lower()
    canonical_key = CITY_ALIASES.get(key, key)
    profile = DEMO_CITIES.get(canonical_key) or DEMO_CITIES.get(key)
    if not profile:
        # Match partial prefix first, then substring
        for city_key, candidate in DEMO_CITIES.items():
            if city_key.startswith(canonical_key) or city_key.startswith(key):
                profile = candidate
                break
    if not profile:
        for city_key, candidate in DEMO_CITIES.items():
            if key in city_key or key in candidate["state"].lower():
                profile = candidate
                break

    if not profile:
        raise WeatherServiceError(
            f'City "{city_query}" was not found. Please check the spelling and try another city.',
            status_code=404,
            code="CITY_NOT_FOUND",
        )

    tz_offset = profile["tz"]
    tz = timezone(timedelta(seconds=tz_offset))
    now_local = datetime.now(tz)
    seed = int(hashlib.md5(profile["name"].encode("utf-8")).hexdigest()[:6], 16)

    now_epoch = int(time.time())
    sunrise_local = now_local.replace(hour=6, minute=38, second=0, microsecond=0)
    sunset_local = now_local.replace(hour=17, minute=54, second=0, microsecond=0)
    base_c = profile["base_c"]
    is_night = now_local.hour < 6 or now_local.hour >= 19
    icon_code = profile["icon"]
    if is_night and icon_code.endswith("d"):
        icon_code = icon_code[:-1] + "n"

    # Build 24h (8 x 3h) realistic curve
    hourly: list[dict[str, Any]] = []
    for step in range(8):
        dt_local = (now_local + timedelta(hours=3 * (step + 1))).replace(minute=0, second=0, microsecond=0)
        wave = -2.2 if dt_local.hour in {0, 3, 6} else (2.4 if dt_local.hour in {12, 15} else 0.3)
        slot_c = base_c + wave + ((seed + step * 7) % 5 - 2) * 0.3
        cond, desc, ic, pop = _DEMO_CONDITION_CYCLE[(seed + step) % len(_DEMO_CONDITION_CYCLE)]
        if step == 0:
            cond, desc, ic = profile["condition"], profile["description"], profile["icon"]
            pop = 0.65 if cond in {"Rain", "Thunderstorm", "Snow"} else 0.12
        if dt_local.hour < 6 or dt_local.hour >= 19:
            ic = ic[:-1] + "n"
        hourly.append(
            {
                "dt": int(dt_local.timestamp()),
                "time_label": dt_local.strftime("%H:%M"),
                "date_label": dt_local.strftime("%a"),
                "temp": _temp_value(slot_c, units),
                "feels_like": _temp_value(slot_c - 1.1, units),
                "humidity": max(30, min(95, profile["humidity"] + ((seed + step * 3) % 13 - 6))),
                "wind_speed": _wind_value(max(1.2, profile["wind_ms"] + ((step % 3) - 1) * 0.7), units),
                "pop": round(pop * 100),
                "condition": cond,
                "description": desc,
                "icon": ic,
            }
        )

    # Build 5-day forecast
    forecast: list[dict[str, Any]] = []
    for day_idx in range(1, 6):
        dt_obj = now_local + timedelta(days=day_idx)
        cond, desc, ic, pop = _DEMO_CONDITION_CYCLE[(seed + day_idx * 2) % len(_DEMO_CONDITION_CYCLE)]
        if profile["base_c"] <= 2 and cond == "Rain":
            cond, desc, ic = "Snow", "light snow showers", "13d"
        drift = ((seed + day_idx * 11) % 7 - 3) * 0.9
        low_c = base_c - 3.6 + drift
        high_c = base_c + 4.1 + drift
        forecast.append(
            {
                "date": dt_obj.strftime("%Y-%m-%d"),
                "day_name": dt_obj.strftime("%A"),
                "day_short": dt_obj.strftime("%a"),
                "date_short": dt_obj.strftime("%b %d"),
                "temp_min": _temp_value(low_c, units),
                "temp_max": _temp_value(high_c, units),
                "avg_temp": _temp_value((low_c + high_c) / 2, units),
                "humidity": max(28, min(95, profile["humidity"] + ((seed + day_idx * 5) % 17 - 8))),
                "wind_speed": _wind_value(max(1.5, profile["wind_ms"] + ((day_idx % 4) - 1.5) * 0.8), units),
                "pop": round(pop * 100),
                "condition": cond,
                "description": desc,
                "icon": ic,
            }
        )

    return {
        "city": profile["name"],
        "country": profile["country"],
        "coordinates": {
            "lat": profile["lat"],
            "lon": profile["lon"],
        },
        "current": {
            "temp": _temp_value(base_c, units),
            "feels_like": _temp_value(base_c - 0.9, units),
            "temp_min": _temp_value(base_c - 2.6, units),
            "temp_max": _temp_value(base_c + 3.1, units),
            "humidity": profile["humidity"],
            "pressure": profile["pressure"],
            "wind_speed": _wind_value(profile["wind_ms"], units),
            "wind_deg": (seed * 3) % 360,
            "visibility": profile["visibility"],
            "clouds": profile["clouds"],
            "uv_index": _estimate_uv_index(
                profile["lat"],
                profile["clouds"],
                profile["condition"],
                now_local.hour,
                seed=seed,
            ),
            "condition": profile["condition"],
            "description": profile["description"],
            "icon": icon_code,
            "sunrise": int(sunrise_local.timestamp()),
            "sunset": int(sunset_local.timestamp()),
            "dt": now_epoch,
            "timezone": tz_offset,
        },
        "air_quality": _estimate_air_quality(profile, seed),
        "hourly": hourly,
        "forecast": forecast,
        "units": units,
        "source": "demo",
        "cached": False,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }


def _request_openweather(url: str, params: dict[str, Any]) -> Any:
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.Timeout as exc:
        raise WeatherServiceError(
            "Weather provider timed out. Please try again in a moment.",
            status_code=504,
            code="UPSTREAM_TIMEOUT",
        ) from exc
    except requests.RequestException as exc:
        raise WeatherServiceError(
            "Could not reach OpenWeather API. Check your internet connection.",
            status_code=502,
            code="UPSTREAM_UNAVAILABLE",
        ) from exc

    if response.status_code == 404:
        raise WeatherServiceError(
            "City not found. Please check the spelling and try again.",
            status_code=404,
            code="CITY_NOT_FOUND",
        )
    if response.status_code == 401:
        raise WeatherServiceError(
            "Invalid OpenWeather API key. Verify OPENWEATHER_API_KEY in backend/.env.",
            status_code=401,
            code="INVALID_API_KEY",
        )
    if response.status_code == 429:
        raise WeatherServiceError(
            "OpenWeather API rate limit reached. Please wait a minute and retry.",
            status_code=429,
            code="RATE_LIMITED",
        )
    if not response.ok:
        raise WeatherServiceError(
            f"OpenWeather API returned an error ({response.status_code}).",
            status_code=502,
            code="UPSTREAM_ERROR",
        )

    return response.json()


def _fuzzy_find_local_city(query: str) -> dict[str, Any] | None:
    """Resolve typos and alternate spellings against local cities and aliases."""
    q = (query or "").strip().lower()
    if len(q) < 3:
        return None
    canonical = CITY_ALIASES.get(q, q)
    if canonical in DEMO_CITIES:
        return DEMO_CITIES[canonical]
    if q in DEMO_CITIES:
        return DEMO_CITIES[q]

    # Fuzzy match against all known city keys and alias keys
    all_keys = list(DEMO_CITIES.keys()) + list(CITY_ALIASES.keys())
    matches = difflib.get_close_matches(q, all_keys, n=1, cutoff=0.72)
    if matches:
        hit = matches[0]
        target = CITY_ALIASES.get(hit, hit)
        return DEMO_CITIES.get(target)
    return None


def _fuzzy_search_local_cities(query: str, limit: int = 6) -> list[dict[str, Any]]:
    q = (query or "").strip().lower()
    if len(q) < 2:
        return []
    all_keys = list(DEMO_CITIES.keys()) + list(CITY_ALIASES.keys())
    hits = difflib.get_close_matches(q, all_keys, n=limit * 2, cutoff=0.68)
    seen: set[str] = set()
    results: list[dict[str, Any]] = []
    for hit in hits:
        target = CITY_ALIASES.get(hit, hit)
        c = DEMO_CITIES.get(target)
        if c and c["name"] not in seen:
            seen.add(c["name"])
            results.append(
                {
                    "name": c["name"],
                    "country": c["country"],
                    "state": c["state"],
                    "lat": c["lat"],
                    "lon": c["lon"],
                }
            )
        if len(results) >= limit:
            break
    return results


def fetch_weather_by_city(city: str, units: str = "metric") -> dict[str, Any]:
    clean_city = (city or "").strip()
    if not clean_city:
        raise WeatherServiceError("Please enter a city name.", status_code=400, code="INVALID_CITY")

    norm_units = "imperial" if units == "imperial" else "metric"
    cache_key = f"city:{clean_city.lower()}:{norm_units}"
    cached_payload = _cache.get(cache_key)
    if cached_payload is not None:
        return {**cached_payload, "cached": True}

    api_key = _get_api_key()
    if not api_key:
        if _open_meteo_enabled():
            lower_key = clean_city.lower()
            canonical = CITY_ALIASES.get(lower_key, lower_key)
            local_profile = DEMO_CITIES.get(canonical) or DEMO_CITIES.get(lower_key)
            try:
                if local_profile:
                    data = open_meteo_service.fetch_weather_by_coords(
                        lat=local_profile["lat"],
                        lon=local_profile["lon"],
                        units=norm_units,
                        city_name=local_profile["name"],
                        country=local_profile["country"],
                    )
                else:
                    geo_matches = open_meteo_service.search_cities(
                        CITY_ALIASES.get(lower_key, clean_city), limit=1
                    )
                    if not geo_matches:
                        fuzzy_local = _fuzzy_find_local_city(clean_city)
                        if fuzzy_local:
                            data = open_meteo_service.fetch_weather_by_coords(
                                lat=fuzzy_local["lat"],
                                lon=fuzzy_local["lon"],
                                units=norm_units,
                                city_name=fuzzy_local["name"],
                                country=fuzzy_local["country"],
                            )
                            _cache.set(cache_key, data, ttl=300)
                            return data
                        raise WeatherServiceError(
                            f'City "{clean_city}" was not found. Please check the spelling and try again.',
                            status_code=404,
                            code="CITY_NOT_FOUND",
                        )
                    top = geo_matches[0]
                    data = open_meteo_service.fetch_weather_by_coords(
                        lat=top["lat"],
                        lon=top["lon"],
                        units=norm_units,
                        city_name=top["name"],
                        country=top["country"],
                    )
                _cache.set(cache_key, data, ttl=300)
                return data
            except WeatherServiceError:
                raise
            except requests.RequestException as exc:
                if _demo_fallback_enabled():
                    data = _build_demo_weather(clean_city, norm_units)
                    _cache.set(cache_key, data, ttl=120)
                    return data
                raise WeatherServiceError(
                    "Could not reach the live weather provider. Please check your internet connection.",
                    status_code=502,
                    code="UPSTREAM_UNAVAILABLE",
                ) from exc

        if _demo_fallback_enabled():
            data = _build_demo_weather(clean_city, norm_units)
            _cache.set(cache_key, data, ttl=120)
            return data
        raise WeatherServiceError(
            "No live weather provider is configured on the server.",
            status_code=503,
            code="API_KEY_MISSING",
        )

    current_data = _request_openweather(
        f"{OPENWEATHER_BASE_URL}/weather",
        {"q": clean_city, "appid": api_key, "units": norm_units},
    )
    forecast_data = _request_openweather(
        f"{OPENWEATHER_BASE_URL}/forecast",
        {"q": clean_city, "appid": api_key, "units": norm_units},
    )

    coord = current_data.get("coord") or {}
    air_pollution_data = None
    if coord.get("lat") is not None and coord.get("lon") is not None:
        try:
            air_pollution_data = _request_openweather(
                f"{OPENWEATHER_BASE_URL}/air_pollution",
                {"lat": coord["lat"], "lon": coord["lon"], "appid": api_key},
            )
        except WeatherServiceError:
            air_pollution_data = None

    normalized = _normalize_openweather_response(
        current_data,
        forecast_data,
        norm_units,
        air_pollution_data=air_pollution_data,
    )
    _cache.set(cache_key, normalized)
    return normalized


def fetch_weather_by_coords(lat: float, lon: float, units: str = "metric") -> dict[str, Any]:
    norm_units = "imperial" if units == "imperial" else "metric"
    cache_key = f"coords:{lat:.3f}:{lon:.3f}:{norm_units}"
    cached_payload = _cache.get(cache_key)
    if cached_payload is not None:
        return {**cached_payload, "cached": True}

    api_key = _get_api_key()
    if not api_key:
        nearest = min(
            DEMO_CITIES.values(),
            key=lambda c: (c["lat"] - lat) ** 2 + (c["lon"] - lon) ** 2,
        )
        dist_sq = (nearest["lat"] - lat) ** 2 + (nearest["lon"] - lon) ** 2
        display_name = nearest["name"] if dist_sq < 0.25 else f"{lat:.2f}, {lon:.2f}"
        display_country = nearest["country"] if dist_sq < 0.25 else ""

        if _open_meteo_enabled():
            try:
                data = open_meteo_service.fetch_weather_by_coords(
                    lat=lat,
                    lon=lon,
                    units=norm_units,
                    city_name=display_name,
                    country=display_country,
                )
                _cache.set(cache_key, data, ttl=300)
                return data
            except requests.RequestException as exc:
                if not _demo_fallback_enabled():
                    raise WeatherServiceError(
                        "Could not reach the live weather provider. Please check your internet connection.",
                        status_code=502,
                        code="UPSTREAM_UNAVAILABLE",
                    ) from exc

        if _demo_fallback_enabled():
            data = _build_demo_weather(nearest["name"], norm_units)
            _cache.set(cache_key, data, ttl=120)
            return data
        raise WeatherServiceError(
            "No live weather provider is configured on the server.",
            status_code=503,
            code="API_KEY_MISSING",
        )

    current_data = _request_openweather(
        f"{OPENWEATHER_BASE_URL}/weather",
        {"lat": lat, "lon": lon, "appid": api_key, "units": norm_units},
    )
    forecast_data = _request_openweather(
        f"{OPENWEATHER_BASE_URL}/forecast",
        {"lat": lat, "lon": lon, "appid": api_key, "units": norm_units},
    )

    coord = current_data.get("coord") or {}
    air_pollution_data = None
    if coord.get("lat") is not None and coord.get("lon") is not None:
        try:
            air_pollution_data = _request_openweather(
                f"{OPENWEATHER_BASE_URL}/air_pollution",
                {"lat": coord["lat"], "lon": coord["lon"], "appid": api_key},
            )
        except WeatherServiceError:
            air_pollution_data = None

    normalized = _normalize_openweather_response(
        current_data,
        forecast_data,
        norm_units,
        air_pollution_data=air_pollution_data,
    )
    _cache.set(cache_key, normalized)
    return normalized


def search_cities(query: str, limit: int = 5) -> list[dict[str, Any]]:
    clean_query = (query or "").strip()
    if len(clean_query) < 2:
        return []

    bounded_limit = max(1, min(limit, 8))
    api_key = _get_api_key()
    if not api_key:
        if _open_meteo_enabled():
            geo_cache_key = f"omgeo:{clean_query.lower()}:{bounded_limit}"
            cached_geo = _cache.get(geo_cache_key)
            if cached_geo is not None:
                return cached_geo
            try:
                query_term = CITY_ALIASES.get(clean_query.lower(), clean_query)
                results = open_meteo_service.search_cities(query_term, limit=bounded_limit)
                if not results:
                    results = _fuzzy_search_local_cities(clean_query, limit=bounded_limit)
                if results:
                    _cache.set(geo_cache_key, results, ttl=1800)
                    return results
            except requests.RequestException:
                pass

        if _demo_fallback_enabled():
            q = clean_query.lower()
            alias_target = CITY_ALIASES.get(q)
            seen: set[str] = set()
            ranked: list[tuple[int, str, dict[str, Any]]] = []
            for city_key, c in DEMO_CITIES.items():
                name_l = c["name"].lower()
                state_l = c["state"].lower()
                country_l = c["country"].lower()
                score: int | None = None
                if alias_target and city_key == alias_target:
                    score = 0
                elif name_l == q:
                    score = 0
                elif name_l.startswith(q):
                    score = 1
                elif any(alias.startswith(q) and target == city_key for alias, target in CITY_ALIASES.items()):
                    score = 2
                elif q in name_l:
                    score = 3
                elif state_l.startswith(q):
                    score = 4
                elif q in state_l or q == country_l:
                    score = 5
                if score is not None and c["name"] not in seen:
                    seen.add(c["name"])
                    ranked.append((score, c["name"], c))
            ranked.sort(key=lambda item: (item[0], item[1]))
            return [
                {
                    "name": c["name"],
                    "country": c["country"],
                    "state": c["state"],
                    "lat": c["lat"],
                    "lon": c["lon"],
                }
                for _, _, c in ranked[:bounded_limit]
            ]
        return []

    cache_key = f"geo:{clean_query.lower()}:{bounded_limit}"
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    raw = _request_openweather(
        f"{OPENWEATHER_GEO_URL}/direct",
        {"q": clean_query, "limit": bounded_limit, "appid": api_key},
    )
    results = [
        {
            "name": item.get("name", ""),
            "country": item.get("country", ""),
            "state": item.get("state", ""),
            "lat": item.get("lat"),
            "lon": item.get("lon"),
        }
        for item in (raw or [])
    ]
    _cache.set(cache_key, results, ttl=1800)
    return results
