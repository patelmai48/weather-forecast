import { AlertTriangle, CloudSun, RefreshCw } from "lucide-react";
import { FEATURED_CITIES } from "../utils/weatherUtils";

export function DashboardSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-12" role="status" aria-label="Loading weather data">
      <div className="space-y-5 lg:col-span-4">
        <div className="glass-card h-[380px] animate-pulse p-6">
          <div className="h-6 w-40 rounded-lg bg-white/10" />
          <div className="mt-2 h-4 w-52 rounded-lg bg-white/5" />
          <div className="mt-10 flex items-center justify-between">
            <div className="space-y-3">
              <div className="h-16 w-32 rounded-2xl bg-white/10" />
              <div className="h-5 w-28 rounded-lg bg-white/10" />
            </div>
            <div className="h-24 w-24 rounded-3xl bg-white/10" />
          </div>
          <div className="mt-10 grid grid-cols-2 gap-3">
            <div className="h-12 rounded-2xl bg-white/5" />
            <div className="h-12 rounded-2xl bg-white/5" />
            <div className="h-12 rounded-2xl bg-white/5" />
            <div className="h-12 rounded-2xl bg-white/5" />
          </div>
        </div>
        <div className="glass-card h-44 animate-pulse p-6">
          <div className="h-4 w-28 rounded bg-white/10" />
          <div className="mt-4 space-y-2.5">
            <div className="h-11 rounded-2xl bg-white/5" />
            <div className="h-11 rounded-2xl bg-white/5" />
          </div>
        </div>
      </div>

      <div className="space-y-5 lg:col-span-8">
        <div className="glass-card h-56 animate-pulse p-6">
          <div className="h-4 w-36 rounded bg-white/10" />
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
            {[1, 2, 3, 4, 5, 6].map((n) => (
              <div key={n} className="h-24 rounded-2xl bg-white/5" />
            ))}
          </div>
        </div>
        <div className="glass-card h-44 animate-pulse p-6">
          <div className="h-4 w-32 rounded bg-white/10" />
          <div className="mt-4 flex gap-3 overflow-hidden">
            {[1, 2, 3, 4, 5, 6].map((n) => (
              <div key={n} className="h-28 min-w-[88px] flex-1 rounded-2xl bg-white/5" />
            ))}
          </div>
        </div>
        <div className="glass-card h-72 animate-pulse p-6">
          <div className="h-4 w-36 rounded bg-white/10" />
          <div className="mt-4 space-y-3">
            {[1, 2, 3, 4, 5].map((n) => (
              <div key={n} className="h-10 rounded-xl bg-white/5" />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export function EmptyWelcomeState({ onSelectCity }) {
  return (
    <div className="glass-card animate-fade-in flex flex-col items-center justify-center px-6 py-16 text-center">
      <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-3xl bg-gradient-to-br from-sky-400/25 to-indigo-500/25 ring-1 ring-white/15">
        <CloudSun className="h-8 w-8 text-amber-300" />
      </div>
      <h2 className="text-2xl font-bold tracking-tight text-white">
        Explore live weather anywhere
      </h2>
      <p className="mt-2 max-w-md text-sm text-slate-300">
        Search for a city above, use your device location, or pick a popular destination below to view current conditions and a 5-day forecast.
      </p>

      <div className="mt-6 flex flex-wrap justify-center gap-2.5">
        {FEATURED_CITIES.map((city) => (
          <button
            key={city.name}
            type="button"
            onClick={() => onSelectCity(city.name)}
            className="glass-button gap-2 rounded-full px-4 py-2 text-xs font-semibold sm:text-sm"
          >
            <span>{city.name}</span>
            <span className="text-[10px] font-bold uppercase text-sky-300">{city.country}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

export function ErrorState({ error, onRetry, onSelectCity }) {
  return (
    <div
      className="glass-card animate-fade-in flex flex-col items-center justify-center px-6 py-14 text-center"
      role="alert"
    >
      <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-rose-500/15 ring-1 ring-rose-400/30">
        <AlertTriangle className="h-7 w-7 text-rose-300" />
      </div>
      <h2 className="text-xl font-bold text-white">Couldn&apos;t load forecast</h2>
      <p className="mt-2 max-w-md text-sm text-slate-300">
        {error?.message || "Something went wrong while fetching weather data."}
      </p>

      <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
        <button
          type="button"
          onClick={onRetry}
          className="inline-flex h-10 items-center gap-2 rounded-xl bg-sky-400 px-4 text-sm font-bold text-slate-950 transition-colors hover:bg-sky-300"
        >
          <RefreshCw className="h-4 w-4" />
          Try again
        </button>
        <button
          type="button"
          onClick={() => onSelectCity("London")}
          className="glass-button h-10 px-4 text-sm font-semibold"
        >
          Load London
        </button>
      </div>
    </div>
  );
}
