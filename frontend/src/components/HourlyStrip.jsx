import { Droplets } from "lucide-react";
import { WeatherIcon } from "./WeatherIcon";
import { formatTemp } from "../utils/weatherUtils";

export function HourlyStrip({ hourly = [], units, source }) {
  if (!hourly.length) return null;

  return (
    <section
      className="glass-card animate-fade-in p-5 sm:p-6"
      aria-label="24-hour weather outlook"
    >
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
          Next 24 Hours
        </h3>
        <span className="text-xs font-medium text-slate-400">3-hour intervals</span>
      </div>

      <div className="no-scrollbar flex gap-3 overflow-x-auto pb-1">
        {hourly.map((slot, idx) => (
          <div
            key={`${slot.dt}-${idx}`}
            className={`glass-tile flex min-w-[88px] flex-1 flex-col items-center gap-2.5 px-3 py-3.5 text-center ${
              idx === 0
                ? "border-sky-400/40 bg-sky-400/15"
                : "hover:border-white/20 hover:bg-white/[0.08]"
            }`}
          >
            <div className="leading-tight">
              <p className="tabular-nums text-xs font-bold text-white">
                {slot.time_label}
              </p>
              <p className="mt-0.5 text-[10px] font-medium uppercase tracking-wide text-slate-400">
                {slot.date_label}
              </p>
            </div>

            <WeatherIcon
              icon={slot.icon}
              condition={slot.condition}
              useRemote={source === "openweather"}
              className="h-9 w-9"
            />

            <p className="tabular-nums text-base font-bold text-white">
              {formatTemp(slot.temp, units, false)}
            </p>

            <span className="inline-flex items-center gap-1 text-[11px] font-medium text-sky-300/90">
              <Droplets className="h-3 w-3" />
              {slot.pop ?? 0}%
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
