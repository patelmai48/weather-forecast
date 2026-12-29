"""SQLite persistence helpers for favourite cities and search history."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather_dashboard.db")


def get_db_path() -> str:
    if os.environ.get("DATABASE_PATH"):
        return os.environ["DATABASE_PATH"]
    if os.environ.get("VERCEL"):
        return "/tmp/weather_dashboard.db"
    return DEFAULT_DB_PATH


@contextmanager
def get_connection(db_path: str | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or get_db_path()
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | None = None) -> None:
    """Create tables and indexes if they do not already exist."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS favorite_cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                country TEXT NOT NULL DEFAULT '',
                lat REAL,
                lon REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_favorite_city_country
                ON favorite_cities (LOWER(city_name), LOWER(country));

            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                country TEXT NOT NULL DEFAULT '',
                lat REAL,
                lon REAL,
                temp_c REAL,
                condition TEXT DEFAULT '',
                icon TEXT DEFAULT '',
                search_count INTEGER NOT NULL DEFAULT 1,
                searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_search_city_country
                ON search_history (LOWER(city_name), LOWER(country));
            """
        )


def check_db_health(db_path: str | None = None) -> bool:
    try:
        with get_connection(db_path) as conn:
            conn.execute("SELECT 1").fetchone()
        return True
    except sqlite3.Error:
        return False


def list_favorites(db_path: str | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, city_name, country, lat, lon, created_at
            FROM favorite_cities
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def add_favorite(
    city_name: str,
    country: str = "",
    lat: float | None = None,
    lon: float | None = None,
    db_path: str | None = None,
) -> tuple[dict[str, Any], bool]:
    """Insert a favourite city. Returns (row, created)."""
    clean_city = city_name.strip()
    clean_country = (country or "").strip().upper()

    with get_connection(db_path) as conn:
        existing = conn.execute(
            """
            SELECT id, city_name, country, lat, lon, created_at
            FROM favorite_cities
            WHERE LOWER(city_name) = LOWER(?) AND LOWER(country) = LOWER(?)
            """,
            (clean_city, clean_country),
        ).fetchone()
        if existing:
            return dict(existing), False

        cursor = conn.execute(
            """
            INSERT INTO favorite_cities (city_name, country, lat, lon)
            VALUES (?, ?, ?, ?)
            """,
            (clean_city, clean_country, lat, lon),
        )
        row = conn.execute(
            """
            SELECT id, city_name, country, lat, lon, created_at
            FROM favorite_cities
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row), True


def delete_favorite(fav_id: int, db_path: str | None = None) -> bool:
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM favorite_cities WHERE id = ?", (fav_id,))
        return cursor.rowcount > 0


def record_search(
    city_name: str,
    country: str = "",
    lat: float | None = None,
    lon: float | None = None,
    temp_c: float | None = None,
    condition: str = "",
    icon: str = "",
    db_path: str | None = None,
) -> dict[str, Any]:
    """Upsert a searched city and bump its search_count and timestamp."""
    clean_city = city_name.strip()
    clean_country = (country or "").strip().upper()

    with get_connection(db_path) as conn:
        existing = conn.execute(
            """
            SELECT id, search_count
            FROM search_history
            WHERE LOWER(city_name) = LOWER(?) AND LOWER(country) = LOWER(?)
            """,
            (clean_city, clean_country),
        ).fetchone()

        if existing:
            conn.execute(
                """
                UPDATE search_history
                SET lat = ?, lon = ?, temp_c = ?, condition = ?, icon = ?,
                    search_count = search_count + 1,
                    searched_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (lat, lon, temp_c, condition, icon, existing["id"]),
            )
            row_id = existing["id"]
        else:
            cursor = conn.execute(
                """
                INSERT INTO search_history (city_name, country, lat, lon, temp_c, condition, icon)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (clean_city, clean_country, lat, lon, temp_c, condition, icon),
            )
            row_id = cursor.lastrowid

        row = conn.execute(
            """
            SELECT id, city_name, country, lat, lon, temp_c, condition, icon, search_count, searched_at
            FROM search_history
            WHERE id = ?
            """,
            (row_id,),
        ).fetchone()
        return dict(row)


def list_history(limit: int = 8, db_path: str | None = None) -> list[dict[str, Any]]:
    bounded_limit = max(1, min(limit, 50))
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, city_name, country, lat, lon, temp_c, condition, icon, search_count, searched_at
            FROM search_history
            ORDER BY searched_at DESC, id DESC
            LIMIT ?
            """,
            (bounded_limit,),
        ).fetchall()
        return [dict(row) for row in rows]


def delete_history_item(history_id: int, db_path: str | None = None) -> bool:
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM search_history WHERE id = ?", (history_id,))
        return cursor.rowcount > 0


def clear_history(db_path: str | None = None) -> int:
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM search_history")
        return cursor.rowcount
