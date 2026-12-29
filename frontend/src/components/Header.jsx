import { CloudSun, LocateFixed, Moon, RefreshCw, Sun } from "lucide-react";
import { SearchBar } from "./SearchBar";

export function Header({
  onSelectCity,
  onUseLocation,
  isLocating,
  units,
  onToggleUnits,
  onRefresh,
  isFetching,
  hasWeather,
  colorMode,
  onToggleColorMode,
}) {
  return (
    <header className="glass-card relative z-30 flex min-w-0 flex-col gap-4 p-4 sm:p-5 lg:flex-row lg:items-center lg:justify-between">
      {/* Brand */}
      <div className="flex items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => onSelectCity("London")}
          className="flex items-center gap-3 text-left transition-opacity hover:opacity-90"
        >
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-400/30 to-indigo-500/30 ring-1 ring-white/15">
            <CloudSun className="h-6 w-6 text-amber-300" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white">
              Skyline Weather
            </h1>
            <p className="text-xs font-medium text-slate-300/80">
              Live Forecast Dashboard
            </p>
          </div>
        </button>

        {/* Mobile compact controls */}
        <div className="flex items-center gap-2 lg:hidden">
          <UnitToggle units={units} onToggleUnits={onToggleUnits} />
        </div>
      </div>

      {/* Search bar */}
      <div className="w-full min-w-0 lg:flex-1 lg:max-w-md">
        <SearchBar onSelectCity={onSelectCity} />
      </div>

      {/* Actions */}
      <div className="flex shrink-0 items-center justify-end gap-2">
        <button
          type="button"
          onClick={onUseLocation}
          disabled={isLocating}
          className="glass-button h-10 gap-2 px-3.5 text-xs font-semibold sm:text-sm"
          title="Use current device location"
          aria-label="Use current device location"
        >
          <LocateFixed className={`h-4 w-4 text-sky-300 ${isLocating ? "animate-pulse" : ""}`} />
          <span className="hidden sm:inline">{isLocating ? "Locating…" : "My Location"}</span>
        </button>

        <button
          type="button"
          onClick={onRefresh}
          disabled={!hasWeather || isFetching}
          className="glass-button h-10 w-10"
          title="Refresh forecast data"
          aria-label="Refresh forecast data"
        >
          <RefreshCw className={`h-4 w-4 text-slate-200 ${isFetching ? "animate-spin text-sky-300" : ""}`} />
        </button>

        <button
          type="button"
          onClick={onToggleColorMode}
          className="glass-button h-10 w-10"
          title={colorMode === "dark" ? "Switch to light theme" : "Switch to dark theme"}
          aria-label={colorMode === "dark" ? "Switch to light theme" : "Switch to dark theme"}
        >
          {colorMode === "dark" ? (
            <Sun className="h-4 w-4 text-amber-300" />
          ) : (
            <Moon className="h-4 w-4 text-slate-700" />
          )}
        </button>

        <div className="hidden lg:block">
          <UnitToggle units={units} onToggleUnits={onToggleUnits} />
        </div>
      </div>
    </header>
  );
}

function UnitToggle({ units, onToggleUnits }) {
  return (
    <div
      className="inline-flex h-10 items-center rounded-xl border border-white/10 bg-slate-950/45 p-1"
      role="group"
      aria-label="Temperature unit selector"
    >
      <button
        type="button"
        onClick={() => onToggleUnits("metric")}
        className={`h-8 rounded-lg px-3 text-xs font-bold transition-all ${
          units === "metric"
            ? "bg-sky-400 text-slate-950 shadow-sm"
            : "text-slate-300 hover:text-white"
        }`}
        aria-pressed={units === "metric"}
      >
        °C
      </button>
      <button
        type="button"
        onClick={() => onToggleUnits("imperial")}
        className={`h-8 rounded-lg px-3 text-xs font-bold transition-all ${
          units === "imperial"
            ? "bg-sky-400 text-slate-950 shadow-sm"
            : "text-slate-300 hover:text-white"
        }`}
        aria-pressed={units === "imperial"}
      >
        °F
      </button>
    </div>
  );
}
