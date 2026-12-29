import {
  Cloud,
  Droplets,
  Eye,
  Gauge,
  Thermometer,
  Wind,
} from "lucide-react";
import {
  formatTemp,
  formatVisibility,
  formatWind,
  getHumidityLabel,
  getPressureLabel,
  getWindDirection,
} from "../utils/weatherUtils";

export function WeatherMetrics({ current, units }) {
  const windDir = getWindDirection(current.wind_deg);

  const metrics = [
    {
      id: "humidity",
      label: "Humidity",
      value: `${current.humidity ?? "--"}%`,
      hint: getHumidityLabel(current.humidity ?? 50),
      icon: Droplets,
      color: "text-sky-300",
      barPercent: Math.min(100, Math.max(0, current.humidity ?? 0)),
      barColor: "from-sky-400 to-cyan-300",
    },
    {
      id: "wind",
      label: "Wind Speed",
      value: formatWind(current.wind_speed, units),
      hint: windDir ? `Direction: ${windDir} (${current.wind_deg}°)` : "Calm breeze",
      icon: Wind,
      color: "text-teal-300",
    },
    {
      id: "pressure",
      label: "Pressure",
      value: current.pressure ? `${current.pressure} hPa` : "--",
      hint: getPressureLabel(current.pressure ?? 1013),
      icon: Gauge,
      color: "text-indigo-300",
    },
    {
      id: "visibility",
      label: "Visibility",
      value: formatVisibility(current.visibility, units),
      hint: (current.visibility ?? 0) >= 8000 ? "Clear horizon" : "Reduced clarity",
      icon: Eye,
      color: "text-emerald-300",
    },
    {
      id: "clouds",
      label: "Cloud Cover",
      value: `${current.clouds ?? 0}%`,
      hint: (current.clouds ?? 0) < 30 ? "Mostly clear" : (current.clouds ?? 0) < 70 ? "Partly cloudy" : "Overcast",
      icon: Cloud,
      color: "text-slate-300",
      barPercent: Math.min(100, Math.max(0, current.clouds ?? 0)),
      barColor: "from-slate-400 to-sky-200",
    },
    {
      id: "feels",
      label: "Feels Like",
      value: formatTemp(current.feels_like, units),
      hint: `Actual ${formatTemp(current.temp, units)}`,
      icon: Thermometer,
      color: "text-amber-300",
    },
  ];

  return (
    <section
      className="glass-card animate-fade-in p-5 sm:p-6"
      aria-label="Key weather metrics"
    >
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
          Today&apos;s Highlights
        </h3>
        <span className="text-xs font-medium text-slate-400">Atmospheric conditions</span>
      </div>

      <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 md:grid-cols-3">
        {metrics.map((metric) => {
          const Icon = metric.icon;
          return (
            <div
              key={metric.id}
              className="glass-tile flex flex-col justify-between p-4 hover:border-white/20 hover:bg-white/[0.07]"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-medium text-slate-400">{metric.label}</span>
                <Icon className={`h-4 w-4 ${metric.color}`} />
              </div>

              <div className="mt-3">
                <p className="tabular-nums text-xl font-bold tracking-tight text-white sm:text-2xl">
                  {metric.value}
                </p>
                {metric.barPercent !== undefined && (
                  <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                    <div
                      className={`h-full rounded-full bg-gradient-to-r ${metric.barColor} transition-all duration-500`}
                      style={{ width: `${metric.barPercent}%` }}
                    />
                  </div>
                )}
                <p className="mt-2 truncate text-xs font-medium text-slate-300">
                  {metric.hint}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
