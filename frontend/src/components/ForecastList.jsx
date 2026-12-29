import { useState } from "react";
import { ChevronDown, Droplets, Thermometer, Wind } from "lucide-react";
import { WeatherIcon } from "./WeatherIcon";
import { capitalize, formatTemp, formatWind } from "../utils/weatherUtils";

export function ForecastList({ forecast = [], units, source }) {
  const [expandedDate, setExpandedDate] = useState(null);

  if (!forecast.length) return null;

  const minOverall = Math.min(...forecast.map((d) => d.temp_min));
  const maxOverall = Math.max(...forecast.map((d) => d.temp_max));
  const span = Math.max(1, maxOverall - minOverall);

  return (
    <section
      className="glass-card animate-fade-in p-5 sm:p-6"
      aria-label="5-day weather forecast"
    >
      <div className="mb-4 flex items-center justify-between gap-2">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
          5-Day Forecast
        </h3>
        <span className="text-xs font-medium text-slate-400">
          Click a day for details
        </span>
      </div>

      <div className="divide-y divide-white/[0.07]">
        {forecast.map((day) => {
          const leftPct = ((day.temp_min - minOverall) / span) * 100;
          const widthPct = Math.max(12, ((day.temp_max - day.temp_min) / span) * 100);
          const isExpanded = expandedDate === day.date;

          return (
            <div key={day.date} className="py-1.5 first:pt-0 last:pb-0">
              <button
                type="button"
                onClick={() => setExpandedDate(isExpanded ? null : day.date)}
                aria-expanded={isExpanded}
                className={`grid w-full grid-cols-[minmax(88px,1.1fr)_auto_1fr_auto_auto] items-center gap-3 rounded-xl px-2.5 py-3 text-left transition-colors sm:grid-cols-[minmax(115px,1.1fr)_minmax(120px,1.1fr)_auto_minmax(135px,1.4fr)_auto] sm:gap-3.5 ${
                  isExpanded
                    ? "bg-white/[0.07]"
                    : "hover:bg-white/[0.05]"
                }`}
              >
                {/* Day & date */}
                <div>
                  <p className="text-sm font-bold text-white">{day.day_name}</p>
                  <p className="text-xs font-medium text-slate-400">{day.date_short}</p>
                </div>

                {/* Condition & icon (desktop shows text) */}
                <div className="flex items-center gap-2.5">
                  <WeatherIcon
                    icon={day.icon}
                    condition={day.condition}
                    useRemote={source === "openweather"}
                    className="h-8 w-8 shrink-0"
                  />
                  <div className="hidden min-w-0 sm:block">
                    <p className="truncate text-sm font-semibold text-slate-100">
                      {capitalize(day.condition)}
                    </p>
                    <p className="truncate text-xs text-slate-300">
                      {capitalize(day.description)}
                    </p>
                  </div>
                </div>

                {/* Rain chance & wind */}
                <div className="hidden items-center gap-3 text-xs font-medium sm:flex">
                  <span className="inline-flex min-w-[44px] items-center gap-1 text-sky-300">
                    <Droplets className="h-3.5 w-3.5" />
                    {day.pop ?? 0}%
                  </span>
                  <span className="hidden items-center gap-1 text-slate-400 md:inline-flex">
                    <Wind className="h-3.5 w-3.5" />
                    {formatWind(day.wind_speed, units)}
                  </span>
                </div>

                {/* Low/High bar */}
                <div className="flex items-center gap-2">
                  <span className="tabular-nums w-8 text-right text-xs font-semibold text-slate-400">
                    {formatTemp(day.temp_min, units, false)}
                  </span>
                  <div className="relative h-2 flex-1 overflow-hidden rounded-full bg-white/10">
                    <div
                      className="absolute bottom-0 top-0 rounded-full bg-gradient-to-r from-sky-400 via-cyan-300 to-amber-300"
                      style={{
                        left: `${Math.min(88, Math.max(0, leftPct))}%`,
                        width: `${Math.min(100 - Math.max(0, leftPct), widthPct)}%`,
                      }}
                    />
                  </div>
                  <span className="tabular-nums w-8 text-left text-xs font-bold text-white">
                    {formatTemp(day.temp_max, units, false)}
                  </span>
                </div>

                {/* Mobile rain badge */}
                <span className="inline-flex items-center gap-1 text-xs font-medium text-sky-300 sm:hidden">
                  <Droplets className="h-3.5 w-3.5" />
                  {day.pop ?? 0}%
                </span>

                <ChevronDown
                  className={`h-4 w-4 shrink-0 text-slate-400 transition-transform duration-200 ${
                    isExpanded ? "rotate-180 text-sky-300" : ""
                  }`}
                />
              </button>

              {isExpanded && (
                <div className="animate-fade-in mb-2 mt-1 grid grid-cols-2 gap-3 rounded-2xl border border-white/[0.08] bg-slate-950/40 p-4 sm:grid-cols-4">
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.03] px-3 py-2.5">
                    <p className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
                      <Thermometer className="h-3.5 w-3.5 text-amber-300" />
                      Avg Temp
                    </p>
                    <p className="tabular-nums mt-1 text-sm font-bold text-white">
                      {formatTemp(day.avg_temp, units)}
                    </p>
                  </div>
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.03] px-3 py-2.5">
                    <p className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
                      <Droplets className="h-3.5 w-3.5 text-sky-300" />
                      Precipitation
                    </p>
                    <p className="tabular-nums mt-1 text-sm font-bold text-white">
                      {day.pop ?? 0}%
                    </p>
                  </div>
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.03] px-3 py-2.5">
                    <p className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
                      <Droplets className="h-3.5 w-3.5 text-cyan-300" />
                      Humidity
                    </p>
                    <p className="tabular-nums mt-1 text-sm font-bold text-white">
                      {day.humidity ?? "--"}%
                    </p>
                  </div>
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.03] px-3 py-2.5">
                    <p className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
                      <Wind className="h-3.5 w-3.5 text-teal-300" />
                      Wind Speed
                    </p>
                    <p className="tabular-nums mt-1 text-sm font-bold text-white">
                      {formatWind(day.wind_speed, units)}
                    </p>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
