"""Vercel Serverless Function entrypoint wrapping the Flask backend."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_PATH", "/tmp/weather_dashboard.db")

from app import app  # noqa: E402, F401
