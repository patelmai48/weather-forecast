import {
  ArrowDown,
  ArrowUp,
  Clock,
  MapPin,
  Star,
  Sunrise,
  Sunset,
} from "lucide-react";
import { WeatherIcon } from "./WeatherIcon";
import {
  capitalize,
  formatDateAtOffset,
  formatTemp,
  formatTimeAtOffset,
} from "../utils/weatherUtils";

export function CurrentWeather({
  weather,
  units,
  isFavorite,
  onToggleFavorite,
  isTogglingFavorite,
  isFetching,
}) {
  const { city, country, current, source, cached } = weather;
  const tzOffset = current.timezone || 0;

  return (
    <section
      className="glass-card animate-fade-in relative flex h-full flex-col justify-between overflow-hidden p-6 sm:p-7"
      aria-label="Current weather overview"
    >
      {/* Subtle decorative glow */}
      <div className="pointer-events-none absolute -right-14 -top-14 h-44 w-44 rounded-full bg-sky-400/15 blur-3xl" />

      {/* Top row: location + favorite toggle */}
      <div className="relative flex items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <MapPin className="h-4 w-4 text-sky-300" />
            <h2 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
              {city}
            </h2>
            {country && (
              <span className="rounded-lg border border-white/15 bg-white/10 px-2 py-0.5 text-xs font-semibold tracking-wide text-slate-200">
                {country}
              </span>
            )}
          </div>
          <p className="mt-1 flex items-center gap-1.5 text-xs font-medium text-slate-300">
            <Clock className="h-3.5 w-3.5 text-slate-400" />
            {formatDateAtOffset(current.dt, tzOffset)} · {formatTimeAtOffset(current.dt, tzOffset)}
          </p>
        </div>

        <button
          type="button"
          onClick={onToggleFavorite}
          disabled={isTogglingFavorite}
          aria-label={isFavorite ? `Remove ${city} from favourites` : `Save ${city} to favourites`}
          aria-pressed={isFavorite}
          title={isFavorite ? "Remove from favourites" : "Save to favourites"}
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border transition-all duration-200 active:scale-95 ${
            isFavorite
              ? "border-amber-300/50 bg-amber-400/20 text-amber-300 shadow-[0_0_20px_rgba(251,191,36,0.2)]"
              : "border-white/10 bg-white/[0.06] text-slate-300 hover:border-amber-300/40 hover:bg-amber-400/10 hover:text-amber-200"
          }`}
        >
          <Star className={`h-5 w-5 ${isFavorite ? "fill-amber-300" : ""}`} />
        </button>
      </div>

      {/* Hero temperature */}
      <div className="relative my-8 flex items-center justify-between gap-6">
        <div className="min-w-0">
          <div className="tabular-nums text-6xl font-extrabold leading-none tracking-tight text-white sm:text-7xl">
            {formatTemp(current.temp, units, false)}
            <span className="ml-1.5 align-top text-2xl font-semibold text-sky-300 sm:text-3xl">
              {units === "imperial" ? "F" : "C"}
            </span>
          </div>
          <p className="mt-3 text-lg font-semibold text-white">
            {capitalize(current.description || current.condition)}
          </p>
          <p className="mt-1 text-sm text-slate-300">
            Feels like <span className="tabular-nums font-semibold text-slate-100">{formatTemp(current.feels_like, units)}</span>
          </p>
        </div>

        <div className="flex h-24 w-24 shrink-0 items-center justify-center rounded-3xl bg-white/[0.05] p-2.5 ring-1 ring-white/10 sm:h-28 sm:w-28 sm:p-3">
          <WeatherIcon
            icon={current.icon}
            condition={current.condition}
            useRemote={source === "openweather"}
            className="h-full w-full"
          />
        </div>
      </div>

      {/* High / Low + Sunrise / Sunset */}
      <div className="relative mt-7 grid grid-cols-2 gap-3">
        <div className="glass-tile flex items-center justify-between px-3.5 py-2.5">
          <span className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
            <ArrowUp className="h-3.5 w-3.5 text-amber-300" /> High
          </span>
          <span className="tabular-nums text-sm font-bold text-white">
            {formatTemp(current.temp_max, units, false)}
          </span>
        </div>

        <div className="glass-tile flex items-center justify-between px-3.5 py-2.5">
          <span className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
            <ArrowDown className="h-3.5 w-3.5 text-sky-300" /> Low
          </span>
          <span className="tabular-nums text-sm font-bold text-white">
            {formatTemp(current.temp_min, units, false)}
          </span>
        </div>

        <div className="glass-tile flex items-center gap-3 px-4 py-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/15 ring-1 ring-amber-300/25">
            <Sunrise className="h-5 w-5 text-amber-300" />
          </div>
          <div className="min-w-0">
            <p className="text-xs font-medium text-slate-300">Sunrise</p>
            <p className="tabular-nums truncate text-sm font-bold text-white">
              {formatTimeAtOffset(current.sunrise, tzOffset)}
            </p>
          </div>
        </div>

        <div className="glass-tile flex items-center gap-3 px-4 py-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-orange-400/15 ring-1 ring-orange-300/25">
            <Sunset className="h-5 w-5 text-orange-300" />
          </div>
          <div className="min-w-0">
            <p className="text-xs font-medium text-slate-300">Sunset</p>
            <p className="tabular-nums truncate text-sm font-bold text-white">
              {formatTimeAtOffset(current.sunset, tzOffset)}
            </p>
          </div>
        </div>
      </div>

      {/* Subtle status footer */}
      <div className="relative mt-5 flex items-center justify-between text-xs font-medium text-slate-300">
        <span className="inline-flex items-center gap-1.5">
          <span
            className={`h-1.5 w-1.5 rounded-full ${
              source === "openweather" || source === "open-meteo"
                ? "bg-emerald-400"
                : "bg-sky-400"
            }`}
          />
          {source === "openweather"
            ? "OpenWeather Live"
            : source === "open-meteo"
              ? "Live Weather"
              : "Local Forecast"}
          {cached && " · Cached"}
        </span>
        {isFetching && <span className="text-sky-300">Updating…</span>}
      </div>
    </section>
  );
}
