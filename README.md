# Skyline Weather — Forecast Dashboard

A responsive full-stack **Weather Forecast Dashboard** built with **React**, **TanStack React Query**, **Tailwind CSS**, **Python Flask**, **SQLite**, and the **OpenWeather API**.

## Features

- **Real-Time Weather & 5-Day Forecast**: Current conditions, temperature, feels-like, daily min/max, humidity, wind speed & direction, pressure, visibility, cloud cover, sunrise/sunset, next 24-hour (3-hour step) outlook, and a 5-day forecast with normalized temperature range bars.
- **Smart City Search & Geolocation**: Debounced city autocomplete, keyboard navigation, direct city search, quick-pick chips, and one-click browser geolocation ("My Location").
- **SQLite Persistence**: Saves **favourite cities** (add/remove with duplicate prevention) and **recent search history** (with search counts, timestamps, single-item removal, and clear-all).
- **TanStack React Query**: Manages fetching, caching (`staleTime`/`gcTime`), background refetch indicators, retry logic, and optimistic updates for favourites and history.
- **Dynamic Atmospheric UI**: Glassmorphic responsive design whose gradient palette adapts to weather conditions and local day/night time, with `°C` / `°F` switching.
- **Resilient States**: Polished loading skeletons, empty welcome state, and actionable error states with retry controls.
- **Optional Demo Mode**: If `OPENWEATHER_API_KEY` is empty locally (`ENABLE_DEMO_FALLBACK=true`), the backend serves clearly labelled sample data for 14 major cities so you can test the entire stack immediately before adding your key. Production (`render.yaml`) sets `ENABLE_DEMO_FALLBACK=false` so missing keys fail explicitly.

## Tech Stack

- **Frontend**: React 18, Vite, TanStack React Query v5, Tailwind CSS, Lucide Icons
- **Backend**: Python 3.10+, Flask 3, Flask-CORS, Requests, Gunicorn, pytest
- **Database**: SQLite3
- **External API**: OpenWeather Current Weather, 5-Day/3-Hour Forecast, and Geocoding APIs
- **Deployment**: Vercel (frontend) & Render (backend)

## Project Structure

```text
weather-forecast-dashboard/
├── backend/
│   ├── app.py               # Flask app factory & REST API endpoints
│   ├── db.py                # SQLite schema & CRUD helpers
│   ├── weather_service.py   # OpenWeather client, TTL cache & optional demo fallback
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Backend environment template
│   └── tests/
│       └── test_api.py      # pytest API test suite
├── frontend/
│   ├── src/
│   │   ├── api/weatherApi.js
│   │   ├── hooks/useWeather.js
│   │   ├── utils/weatherUtils.js
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── SearchBar.jsx
│   │   │   ├── CurrentWeather.jsx
│   │   │   ├── WeatherMetrics.jsx
│   │   │   ├── HourlyStrip.jsx
│   │   │   ├── ForecastList.jsx
│   │   │   ├── FavoritesPanel.jsx
│   │   │   ├── RecentSearches.jsx
│   │   │   ├── StatusStates.jsx
│   │   │   └── WeatherIcon.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── vercel.json          # SPA rewrite rules for Vercel
│   ├── .env.example         # Frontend environment template
│   ├── package.json
│   └── vite.config.js       # Local /api proxy to Flask
├── render.yaml              # Render blueprint for backend deployment
└── README.md
```

## REST API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Service health, SQLite status, and API mode (`live` / `demo`) |
| `GET` | `/api/weather?city=London&units=metric` | Current weather, 24h outlook, and 5-day forecast (logs search in SQLite) |
| `GET` | `/api/weather/coords?lat=51.5&lon=-0.1&units=metric` | Weather & forecast by geographic coordinates |
| `GET` | `/api/cities/search?q=lon&limit=6` | City autocomplete suggestions |
| `GET` | `/api/favorites` | List saved favourite cities |
| `POST` | `/api/favorites` | Add a favourite city (`{ city_name, country, lat, lon }`) |
| `DELETE` | `/api/favorites/:id` | Remove a favourite city by ID |
| `GET` | `/api/history?limit=8` | List recent searched cities |
| `DELETE` | `/api/history/:id` | Delete a single search history entry |
| `DELETE` | `/api/history` | Clear all search history |

## Local Setup

### 1. Backend (Flask + SQLite)

```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # Windows: Copy-Item .env.example .env
```

Open `backend/.env` and add your free [OpenWeather API key](https://openweathermap.org/api):

```env
OPENWEATHER_API_KEY=your_api_key_here
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
ENABLE_DEMO_FALLBACK=true
```

Start the Flask server:

```bash
python app.py
```

The API will run on `http://localhost:5000`. Run the automated API tests with:

```bash
pytest
```

### 2. Frontend (React + Vite)

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173` in your browser. In local dev, Vite automatically proxies `/api/*` requests to `http://127.0.0.1:5000`.

## Deployment

### Deploy Backend on Render

1. Push this repository to GitHub.
2. In Render, click **New +** → **Blueprint** (or **Web Service**) and connect your GitHub repository.
3. Render automatically detects `render.yaml` (`rootDir: backend`, `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`).
4. Set the secret environment variables in Render:
   - `OPENWEATHER_API_KEY` — your OpenWeather API key
   - `CORS_ORIGINS` — your Vercel frontend URL (e.g. `https://your-app.vercel.app`)
5. Verify `https://<your-render-service>.onrender.com/api/health` returns `{"status":"ok","database":"connected","mode":"live"}`.

> **Note on SQLite on Render**: Render's free tier uses an ephemeral filesystem, so the SQLite database resets on redeploy/restart. Attach a Render Persistent Disk (e.g. mounted at `/var/data` with `DATABASE_PATH=/var/data/weather_dashboard.db`) or swap in PostgreSQL if you want permanent cloud persistence.

### Deploy Frontend on Vercel

1. In Vercel, click **Add New…** → **Project** and import the same GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Add the environment variable:
   - `VITE_API_BASE_URL` = `https://<your-render-service>.onrender.com/api`
4. Click **Deploy**. `frontend/vercel.json` handles SPA rewrites automatically.

## License

MIT
