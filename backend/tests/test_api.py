"""Automated API tests for the Weather Forecast Dashboard backend."""

from __future__ import annotations

import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
import weather_service


@pytest.fixture()
def client(monkeypatch):
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_weather.db")
        monkeypatch.setenv("DATABASE_PATH", db_path)
        monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
        monkeypatch.setenv("ENABLE_OPEN_METEO", "false")
        monkeypatch.setenv("ENABLE_DEMO_FALLBACK", "true")
        weather_service.clear_cache()

        app = create_app({"TESTING": True, "DATABASE_PATH": db_path})
        with app.test_client() as test_client:
            yield test_client


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert data["mode"] == "demo"


def test_weather_city_and_history_tracking(client):
    res = client.get("/api/weather?city=Tokyo&units=metric")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["city"] == "Tokyo"
    assert payload["country"] == "JP"
    assert len(payload["forecast"]) == 5
    assert len(payload["hourly"]) == 8
    assert payload["source"] == "demo"
    assert "temp" in payload["current"]
    assert "humidity" in payload["current"]
    assert "wind_speed" in payload["current"]

    # Second call should hit cache
    res2 = client.get("/api/weather?city=Tokyo&units=metric")
    assert res2.status_code == 200
    assert res2.get_json()["cached"] is True

    # History should contain Tokyo with search_count == 2
    hist = client.get("/api/history").get_json()["history"]
    assert len(hist) == 1
    assert hist[0]["city_name"] == "Tokyo"
    assert hist[0]["search_count"] == 2


def test_weather_validation_and_not_found(client):
    assert client.get("/api/weather").status_code == 400
    not_found = client.get("/api/weather?city=NoSuchCityXYZ")
    assert not_found.status_code == 404
    assert not_found.get_json()["code"] == "CITY_NOT_FOUND"


def test_weather_by_coords(client):
    res = client.get("/api/weather/coords?lat=51.5074&lon=-0.1278&units=imperial")
    assert res.status_code == 200
    data = res.get_json()
    assert data["city"] == "London"
    assert data["units"] == "imperial"

    bad = client.get("/api/weather/coords?lat=999&lon=0")
    assert bad.status_code == 400


def test_favorites_crud_and_deduplication(client):
    # Initially empty
    assert client.get("/api/favorites").get_json()["favorites"] == []

    # Create
    created = client.post(
        "/api/favorites",
        json={"city_name": "Paris", "country": "FR", "lat": 48.8566, "lon": 2.3522},
    )
    assert created.status_code == 201
    fav = created.get_json()["favorite"]
    assert fav["city_name"] == "Paris"

    # Duplicate rejected (case-insensitive)
    dup = client.post("/api/favorites", json={"city_name": "paris", "country": "fr"})
    assert dup.status_code == 409

    # List
    items = client.get("/api/favorites").get_json()["favorites"]
    assert len(items) == 1

    # Delete
    deleted = client.delete(f"/api/favorites/{fav['id']}")
    assert deleted.status_code == 200
    assert client.get("/api/favorites").get_json()["favorites"] == []

    # Delete missing
    assert client.delete(f"/api/favorites/{fav['id']}").status_code == 404


def test_city_search_and_clear_history(client):
    res = client.get("/api/cities/search?q=lon")
    assert res.status_code == 200
    names = [item["name"] for item in res.get_json()["results"]]
    assert "London" in names

    client.get("/api/weather?city=Mumbai")
    client.get("/api/weather?city=Sydney")
    assert len(client.get("/api/history").get_json()["history"]) == 2

    cleared = client.delete("/api/history")
    assert cleared.status_code == 200
    assert cleared.get_json()["removed"] == 2
    assert client.get("/api/history").get_json()["history"] == []
