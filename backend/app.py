"""Flask REST API for the Weather Forecast Dashboard."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

import db
import weather_service

load_dotenv()

FRONTEND_DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"


def _to_celsius(temp: float, units: str) -> float:
    if units == "imperial":
        return round((temp - 32) * 5 / 9, 1)
    return round(temp, 1)


def _record_weather_lookup(payload: dict[str, Any]) -> None:
    current = payload.get("current") or {}
    coords = payload.get("coordinates") or {}
    temp_val = current.get("temp")
    temp_c = _to_celsius(float(temp_val), payload.get("units", "metric")) if temp_val is not None else None
    db.record_search(
        city_name=payload.get("city", ""),
        country=payload.get("country", ""),
        lat=coords.get("lat"),
        lon=coords.get("lon"),
        temp_c=temp_c,
        condition=current.get("condition", ""),
        icon=current.get("icon", ""),
    )


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, static_folder=None)
    if test_config:
        app.config.update(test_config)
        if "DATABASE_PATH" in test_config:
            os.environ["DATABASE_PATH"] = test_config["DATABASE_PATH"]

    frontend_dist = Path(app.config.get("FRONTEND_DIST_DIR", FRONTEND_DIST_DIR)).resolve()

    raw_origins = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    )
    origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    CORS(app, resources={r"/api/*": {"origins": origins or "*"}})

    db.init_db()

    @app.errorhandler(weather_service.WeatherServiceError)
    def handle_weather_error(exc: weather_service.WeatherServiceError):
        return jsonify({"error": exc.message, "code": exc.code}), exc.status_code

    @app.errorhandler(404)
    def handle_not_found(_exc):
        return jsonify({"error": "Endpoint not found.", "code": "NOT_FOUND"}), 404

    @app.errorhandler(500)
    def handle_server_error(_exc):
        return jsonify({"error": "Unexpected server error.", "code": "SERVER_ERROR"}), 500

    @app.get("/")
    def index():
        index_file = frontend_dist / "index.html"
        if index_file.is_file():
            return send_from_directory(frontend_dist, "index.html")
        return jsonify(
            {
                "service": "Weather Forecast Dashboard API",
                "status": "ok",
                "mode": weather_service.get_service_mode(),
                "docs": {
                    "health": "/api/health",
                    "weather": "/api/weather?city=London&units=metric",
                    "coords": "/api/weather/coords?lat=51.5074&lon=-0.1278&units=metric",
                    "city_search": "/api/cities/search?q=lon",
                    "favorites": "/api/favorites",
                    "history": "/api/history",
                },
            }
        )

    @app.get("/<path:asset_path>")
    def serve_frontend(asset_path: str):
        if asset_path == "api" or asset_path.startswith("api/"):
            return jsonify({"error": "Endpoint not found.", "code": "NOT_FOUND"}), 404

        if frontend_dist.is_dir():
            target = (frontend_dist / asset_path).resolve()
            if target.is_file() and frontend_dist in target.parents:
                return send_from_directory(frontend_dist, asset_path)
            index_file = frontend_dist / "index.html"
            if index_file.is_file():
                return send_from_directory(frontend_dist, "index.html")

        return jsonify({"error": "Endpoint not found.", "code": "NOT_FOUND"}), 404

    @app.get("/api/health")
    def health():
        db_ok = db.check_db_health()
        return (
            jsonify(
                {
                    "status": "ok" if db_ok else "degraded",
                    "database": "connected" if db_ok else "error",
                    "mode": weather_service.get_service_mode(),
                }
            ),
            200 if db_ok else 503,
        )

    @app.get("/api/weather")
    def get_weather():
        city = (request.args.get("city") or "").strip()
        units = (request.args.get("units") or "metric").strip().lower()
        track = (request.args.get("track") or "true").strip().lower() != "false"

        if not city:
            return jsonify({"error": "Query parameter 'city' is required.", "code": "MISSING_CITY"}), 400
        if len(city) > 100:
            return jsonify({"error": "City name is too long.", "code": "INVALID_CITY"}), 400
        if units not in {"metric", "imperial"}:
            units = "metric"

        payload = weather_service.fetch_weather_by_city(city, units=units)
        if track:
            _record_weather_lookup(payload)
        return jsonify(payload)

    @app.get("/api/weather/coords")
    def get_weather_by_coords():
        lat_raw = request.args.get("lat")
        lon_raw = request.args.get("lon")
        units = (request.args.get("units") or "metric").strip().lower()
        track = (request.args.get("track") or "true").strip().lower() != "false"

        try:
            lat = float(lat_raw)  # type: ignore[arg-type]
            lon = float(lon_raw)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return (
                jsonify({"error": "Valid numeric 'lat' and 'lon' query parameters are required.", "code": "INVALID_COORDS"}),
                400,
            )

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return (
                jsonify({"error": "Coordinates out of valid latitude/longitude bounds.", "code": "INVALID_COORDS"}),
                400,
            )
        if units not in {"metric", "imperial"}:
            units = "metric"

        payload = weather_service.fetch_weather_by_coords(lat, lon, units=units)
        if track:
            _record_weather_lookup(payload)
        return jsonify(payload)

    @app.get("/api/cities/search")
    def city_search():
        query = (request.args.get("q") or "").strip()
        try:
            limit = int(request.args.get("limit", "6"))
        except ValueError:
            limit = 6
        results = weather_service.search_cities(query, limit=limit)
        return jsonify({"results": results, "mode": weather_service.get_service_mode()})

    @app.get("/api/favorites")
    def get_favorites():
        return jsonify({"favorites": db.list_favorites()})

    @app.post("/api/favorites")
    def create_favorite():
        body = request.get_json(silent=True) or {}
        city_name = (body.get("city_name") or "").strip()
        country = (body.get("country") or "").strip()
        lat = body.get("lat")
        lon = body.get("lon")

        if not city_name:
            return jsonify({"error": "'city_name' is required.", "code": "MISSING_CITY"}), 400
        if len(city_name) > 100:
            return jsonify({"error": "'city_name' is too long.", "code": "INVALID_CITY"}), 400

        try:
            lat_val = float(lat) if lat is not None else None
            lon_val = float(lon) if lon is not None else None
        except (TypeError, ValueError):
            return jsonify({"error": "'lat' and 'lon' must be numeric.", "code": "INVALID_COORDS"}), 400

        favorite, created = db.add_favorite(
            city_name=city_name,
            country=country,
            lat=lat_val,
            lon=lon_val,
        )
        if not created:
            return (
                jsonify({"error": f"{city_name} is already in your favourites.", "code": "DUPLICATE_FAVORITE", "favorite": favorite}),
                409,
            )
        return jsonify({"favorite": favorite}), 201

    @app.delete("/api/favorites/<int:fav_id>")
    def remove_favorite(fav_id: int):
        deleted = db.delete_favorite(fav_id)
        if not deleted:
            return jsonify({"error": "Favourite city not found.", "code": "NOT_FOUND"}), 404
        return jsonify({"deleted": True, "id": fav_id})

    @app.get("/api/history")
    def get_history():
        try:
            limit = int(request.args.get("limit", "8"))
        except ValueError:
            limit = 8
        return jsonify({"history": db.list_history(limit=limit)})

    @app.delete("/api/history/<int:history_id>")
    def remove_history_item(history_id: int):
        deleted = db.delete_history_item(history_id)
        if not deleted:
            return jsonify({"error": "History entry not found.", "code": "NOT_FOUND"}), 404
        return jsonify({"deleted": True, "id": history_id})

    @app.delete("/api/history")
    def clear_all_history():
        removed = db.clear_history()
        return jsonify({"cleared": True, "removed": removed})

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
