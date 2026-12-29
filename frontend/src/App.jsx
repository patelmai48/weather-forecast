import { useEffect, useMemo, useState } from "react";
import { AlertCircle, Info } from "lucide-react";
import { Header } from "./components/Header";
import { CurrentWeather } from "./components/CurrentWeather";
import { WeatherAlerts } from "./components/WeatherAlerts";
import { WeatherMetrics } from "./components/WeatherMetrics";
import { AirQualityUvPanel } from "./components/AirQualityUvPanel";
import { HourlyStrip } from "./components/HourlyStrip";
import { ForecastList } from "./components/ForecastList";
import { FavoritesPanel } from "./components/FavoritesPanel";
import { RecentSearches } from "./components/RecentSearches";
import {
  DashboardSkeleton,
  EmptyWelcomeState,
  ErrorState,
} from "./components/StatusStates";
import {
  useAddFavorite,
  useClearHistory,
  useDeleteFavorite,
  useDeleteHistoryItem,
  useFavorites,
  useHistory,
  useWeatherQuery,
} from "./hooks/useWeather";
import { FEATURED_CITIES, getAtmosphericTheme } from "./utils/weatherUtils";

const STORAGE_CITY_KEY = "skyline_last_city";
const STORAGE_UNITS_KEY = "skyline_units";
const STORAGE_THEME_KEY = "skyline_theme";

export default function App() {
  const [units, setUnits] = useState(() => {
    try {
      return localStorage.getItem(STORAGE_UNITS_KEY) === "imperial" ? "imperial" : "metric";
    } catch {
      return "metric";
    }
  });

  const [location, setLocation] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_CITY_KEY);
      return { type: "city", city: saved || "London" };
    } catch {
      return { type: "city", city: "London" };
    }
  });

  const [colorMode, setColorMode] = useState(() => {
    try {
      return localStorage.getItem(STORAGE_THEME_KEY) === "light" ? "light" : "dark";
    } catch {
      return "dark";
    }
  });

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", colorMode);
    try {
      localStorage.setItem(STORAGE_THEME_KEY, colorMode);
    } catch {
      // Ignore storage errors
    }
  }, [colorMode]);

  const handleToggleColorMode = () => {
    setColorMode((prev) => (prev === "dark" ? "light" : "dark"));
  };

  const [isLocating, setIsLocating] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (message, tone = "info") => {
    setToast({ message, tone });
  };

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 3500);
    return () => clearTimeout(timer);
  }, [toast]);

  const weatherQuery = useWeatherQuery(location, units);
  const favoritesQuery = useFavorites();
  const historyQuery = useHistory(8);

  const addFavorite = useAddFavorite();
  const deleteFavorite = useDeleteFavorite();
  const clearHistory = useClearHistory();
  const deleteHistoryItem = useDeleteHistoryItem();

  const weather = weatherQuery.data;
  const favorites = favoritesQuery.data ?? [];
  const history = historyQuery.data ?? [];

  // Persist last successful city lookup
  useEffect(() => {
    if (weather?.city) {
      try {
        localStorage.setItem(STORAGE_CITY_KEY, weather.city);
      } catch {
        // Ignore storage errors
      }
    }
  }, [weather?.city]);

  const handleToggleUnits = (nextUnits) => {
    setUnits(nextUnits);
    try {
      localStorage.setItem(STORAGE_UNITS_KEY, nextUnits);
    } catch {
      // Ignore storage errors
    }
  };

  const handleSelectCity = (cityName) => {
    const clean = cityName.trim();
    if (!clean) return;
    setLocation({ type: "city", city: clean });
  };

  const handleUseLocation = () => {
    if (!navigator.geolocation) {
      showToast("Geolocation is not supported by this browser.", "error");
      return;
    }
    setIsLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setIsLocating(false);
        setLocation({
          type: "coords",
          lat: Number(pos.coords.latitude.toFixed(4)),
          lon: Number(pos.coords.longitude.toFixed(4)),
        });
      },
      () => {
        setIsLocating(false);
        showToast("Location permission denied. Search for a city instead.", "error");
      },
      { timeout: 8000 }
    );
  };

  const matchedFavorite = useMemo(() => {
    if (!weather?.city) return null;
    return favorites.find(
      (fav) =>
        fav.city_name.toLowerCase() === weather.city.toLowerCase() &&
        (!weather.country || !fav.country || fav.country.toLowerCase() === weather.country.toLowerCase())
    );
  }, [favorites, weather?.city, weather?.country]);

  const handleToggleFavorite = () => {
    if (!weather?.city) return;
    if (matchedFavorite) {
      deleteFavorite.mutate(matchedFavorite.id, {
        onSuccess: () => showToast(`Removed ${weather.city} from favourites.`, "info"),
        onError: (err) => showToast(err.message, "error"),
      });
    } else {
      addFavorite.mutate(
        {
          city_name: weather.city,
          country: weather.country || "",
          lat: weather.coordinates?.lat,
          lon: weather.coordinates?.lon,
        },
        {
          onSuccess: () => showToast(`Saved ${weather.city} to favourites.`, "success"),
          onError: (err) => showToast(err.message, "error"),
        }
      );
    }
  };

  const theme = getAtmosphericTheme(
    weather?.current?.condition,
    weather?.current?.icon
  );

  return (
    <div
      className={`skyline-root relative min-h-screen overflow-x-clip bg-gradient-to-br ${theme.bg} transition-colors duration-700`}
    >
      {/* Ambient background orbs */}
      <div
        className={`skyline-orb pointer-events-none fixed -left-24 -top-24 h-[420px] w-[420px] rounded-full blur-3xl transition-colors duration-700 ${theme.orb1}`}
      />
      <div
        className={`skyline-orb pointer-events-none fixed -bottom-32 -right-24 h-[460px] w-[460px] rounded-full blur-3xl transition-colors duration-700 ${theme.orb2}`}
      />

      <div className="relative z-10 mx-auto max-w-6xl px-4 pb-8 pt-6 sm:px-6 lg:px-8">
        <Header
          onSelectCity={handleSelectCity}
          onUseLocation={handleUseLocation}
          isLocating={isLocating}
          units={units}
          onToggleUnits={handleToggleUnits}
          onRefresh={() => weatherQuery.refetch()}
          isFetching={weatherQuery.isFetching}
          hasWeather={Boolean(location)}
          colorMode={colorMode}
          onToggleColorMode={handleToggleColorMode}
        />

        {/* Quick city chips */}
        <div className="no-scrollbar mt-5 flex items-center gap-2.5 overflow-x-auto pb-1">
          <span className="shrink-0 text-xs font-semibold uppercase tracking-wider text-slate-300">
            Quick cities:
          </span>
          {FEATURED_CITIES.map((city) => {
            const active =
              weather?.city?.toLowerCase() === city.name.toLowerCase();
            return (
              <button
                key={city.name}
                type="button"
                onClick={() => handleSelectCity(city.name)}
                className={`shrink-0 rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all ${
                  active
                    ? "border-sky-400/50 bg-sky-400/20 text-white"
                    : "border-white/10 bg-white/[0.04] text-slate-200 hover:border-white/25 hover:bg-white/[0.1] hover:text-white"
                }`}
              >
                {city.name}
              </button>
            );
          })}
        </div>

        {/* Main dashboard content */}
        <main className="mt-6">
          {!location ? (
            <EmptyWelcomeState onSelectCity={handleSelectCity} />
          ) : weatherQuery.isLoading && !weather ? (
            <DashboardSkeleton />
          ) : weatherQuery.isError && !weather ? (
            <ErrorState
              error={weatherQuery.error}
              onRetry={() => weatherQuery.refetch()}
              onSelectCity={handleSelectCity}
            />
          ) : weather ? (
            <>
              {weatherQuery.isError && (
                <div
                  className="mb-4 flex items-center justify-between gap-3 rounded-2xl border border-rose-400/30 bg-rose-500/15 px-4 py-3 text-xs text-rose-100 backdrop-blur-md"
                  role="alert"
                >
                  <span className="flex items-center gap-2">
                    <AlertCircle className="h-4 w-4 shrink-0 text-rose-300" />
                    {weatherQuery.error?.message || "Could not refresh forecast."}
                  </span>
                  <button
                    type="button"
                    onClick={() => weatherQuery.refetch()}
                    className="shrink-0 font-bold text-rose-200 underline underline-offset-2 hover:text-white"
                  >
                    Retry
                  </button>
                </div>
              )}

              <div className="flex flex-col gap-6">
                {/* Row 1: Hero weather (left) + Highlights / UV & AQI (right) */}
                <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-stretch">
                  <div className="lg:col-span-4">
                    <CurrentWeather
                      weather={weather}
                      units={units}
                      isFavorite={Boolean(matchedFavorite)}
                      onToggleFavorite={handleToggleFavorite}
                      isTogglingFavorite={addFavorite.isPending || deleteFavorite.isPending}
                      isFetching={weatherQuery.isFetching}
                    />
                  </div>

                  <div className="flex flex-col gap-6 lg:col-span-8">
                    <WeatherAlerts weather={weather} units={units} />
                    <WeatherMetrics current={weather.current} units={units} />
                    <AirQualityUvPanel
                      current={weather.current}
                      airQuality={weather.air_quality}
                    />
                  </div>
                </div>

                {/* Row 2: Full-width Next 24 Hours (all 8 intervals visible on desktop) */}
                <HourlyStrip
                  hourly={weather.hourly}
                  units={units}
                  source={weather.source}
                />

                {/* Row 3: Full-width 5-Day Forecast */}
                <ForecastList
                  forecast={weather.forecast}
                  units={units}
                  source={weather.source}
                />

                {/* Row 4: Balanced bottom row for Favourites & Recent Searches */}
                <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-stretch">
                  <div className={history.length ? "lg:col-span-5" : "lg:col-span-12"}>
                    <FavoritesPanel
                      favorites={favorites}
                      isLoading={favoritesQuery.isLoading}
                      activeCity={weather.city}
                      onSelectCity={handleSelectCity}
                      onRemoveFavorite={(id) =>
                        deleteFavorite.mutate(id, {
                          onSuccess: () => showToast("Removed from favourites.", "info"),
                          onError: (err) => showToast(err.message, "error"),
                        })
                      }
                    />
                  </div>

                  {history.length > 0 && (
                    <div className="lg:col-span-7">
                      <RecentSearches
                        history={history}
                        units={units}
                        onSelectCity={handleSelectCity}
                        onDeleteItem={(id) => deleteHistoryItem.mutate(id)}
                        onClearAll={() =>
                          clearHistory.mutate(undefined, {
                            onSuccess: () => showToast("Search history cleared.", "info"),
                          })
                        }
                        isClearing={clearHistory.isPending}
                      />
                    </div>
                  )}
                </div>
              </div>
            </>
          ) : null}
        </main>

        {/* Footer */}
        <footer className="mt-8 flex flex-col items-center justify-between gap-2 border-t border-white/10 pt-5 text-xs text-slate-400 sm:flex-row">
          <p>
            Skyline Weather Dashboard · React, TanStack Query, Tailwind CSS, Flask &amp; SQLite
          </p>
          <p>
            {weather?.source === "openweather"
              ? "Weather data provided by OpenWeather API"
              : weather?.source === "open-meteo"
                ? "Live weather data provided by Open-Meteo"
                : "Current conditions & 5-day forecast"}
          </p>
        </footer>
      </div>

      {/* Toast notification */}
      {toast && (
        <div
          role="status"
          className={`fixed bottom-5 right-5 z-50 flex items-center gap-2.5 rounded-2xl border px-4 py-3 text-xs font-semibold shadow-2xl backdrop-blur-xl sm:text-sm ${
            toast.tone === "error"
              ? "border-rose-400/40 bg-rose-950/85 text-rose-100"
              : toast.tone === "success"
                ? "border-emerald-400/40 bg-emerald-950/85 text-emerald-100"
                : "border-sky-400/40 bg-slate-900/90 text-slate-100"
          }`}
        >
          <Info className="h-4 w-4 shrink-0" />
          {toast.message}
        </div>
      )}
    </div>
  );
}
