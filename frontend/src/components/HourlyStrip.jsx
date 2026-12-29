import { useState } from "react";
import { Droplets, Thermometer, Wind, X } from "lucide-react";
import { WeatherIcon } from "./WeatherIcon";
import { capitalize, formatTemp, formatWind } from "../utils/weatherUtils";

export function HourlyStrip({ hourly = [], units, source }) {
  const [selectedIndex, setSelectedIndex] = useState(null);

  if (!hourly.length) return null;

  const selectedSlot =
    selectedIndex !== null && selectedIndex < hourly.length
      ? hourly[selectedIndex]
      : null;

  return (
    <section
      className="glass-card animate-fade-in p-5 sm:p-6"
      aria-label="24-hour weather outlook"
    >
      <div className="mb-4 flex items-center justify-between gap-2">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
          Next 24 Hours
        </h3>
        <span className="text-xs font-medium text-slate-400">
          Tap a slot for details
        </span>
      </div>

      <div className="no-scrollbar flex gap-3 overflow-x-auto pb-1">
        {hourly.map((slot, idx) => {
          const isSelected = selectedIndex === idx;
          return (
            <button
              key={`${slot.dt}-${idx}`}
              type="button"
              onClick={() => setSelectedIndex(isSelected ? null : idx)}
              aria-expanded={isSelected}
              className={`glass-tile flex min-w-[96px] flex-1 flex-col items-center gap-2.5 px-3.5 py-4 text-center transition-all active:scale-[0.98] ${
                isSelected
                  ? "border-sky-300/70 bg-sky-400/20 ring-1 ring-sky-300/40"
                  : idx === 0
                    ? "border-sky-400/40 bg-sky-400/15 hover:border-sky-300/60"
                    : "hover:border-white/25 hover:bg-white/[0.09]"
              }`}
            >
              <div className="leading-tight">
                <p className="tabular-nums text-sm font-bold text-white">
                  {slot.time_label}
                </p>
                <p className="mt-0.5 text-xs font-medium uppercase tracking-wide text-slate-300">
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

              <span className="inline-flex items-center gap-1 text-xs font-medium text-sky-300">
                <Droplets className="h-3.5 w-3.5" />
                {slot.pop ?? 0}%
              </span>
            </button>
          );
        })}
      </div>

      {/* Expandable hourly detail panel */}
      {selectedSlot && (
        <div className="animate-fade-in mt-4 rounded-2xl border border-sky-400/25 bg-slate-950/45 p-4">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <WeatherIcon
                icon={selectedSlot.icon}
                condition={selectedSlot.condition}
                useRemote={source === "openweather"}
                className="h-10 w-10 shrink-0"
              />
              <div>
                <p className="text-sm font-bold text-white">
                  {selectedSlot.date_label} · {selectedSlot.time_label}
                </p>
                <p className="text-xs text-slate-300">
                  {capitalize(selectedSlot.description || selectedSlot.condition)}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setSelectedIndex(null)}
              aria-label="Close hourly details"
              className="flex h-7 w-7 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-white/10 hover:text-white"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="mt-3 grid grid-cols-2 gap-2.5 sm:grid-cols-4">
            <DetailTile
              icon={Thermometer}
              color="text-amber-300"
              label="Feels Like"
              value={formatTemp(selectedSlot.feels_like, units)}
            />
            <DetailTile
              icon={Droplets}
              color="text-sky-300"
              label="Precipitation"
              value={`${selectedSlot.pop ?? 0}%`}
            />
            <DetailTile
              icon={Droplets}
              color="text-cyan-300"
              label="Humidity"
              value={`${selectedSlot.humidity ?? "--"}%`}
            />
            <DetailTile
              icon={Wind}
              color="text-teal-300"
              label="Wind"
              value={formatWind(selectedSlot.wind_speed, units)}
            />
          </div>
        </div>
      )}
    </section>
  );
}

function DetailTile({ icon: Icon, color, label, value }) {
  return (
    <div className="rounded-xl border border-white/[0.08] bg-white/[0.04] px-3 py-2">
      <p className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
        <Icon className={`h-3.5 w-3.5 ${color}`} />
        {label}
      </p>
      <p className="tabular-nums mt-0.5 text-sm font-bold text-white">{value}</p>
    </div>
  );
}
