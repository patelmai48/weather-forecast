import { useState } from "react";
import { Info, ShieldCheck, Sun, Wind, X } from "lucide-react";

const POLLUTANT_INFO = {
  pm2_5: {
    label: "PM2.5",
    fullName: "Fine Particulate Matter",
    description:
      "Microscopic airborne particles (≤ 2.5 µm) that can penetrate deep into the lungs and bloodstream.",
    getStatus: (v) =>
      v <= 15 ? "Low & clean" : v <= 35 ? "Moderate" : v <= 75 ? "Elevated — sensitive groups take care" : "High — limit outdoor exposure",
  },
  pm10: {
    label: "PM10",
    fullName: "Coarse Particulate Matter",
    description:
      "Inhalable dust, pollen, and smoke particles (≤ 10 µm) that can irritate eyes, nose, and airways.",
    getStatus: (v) =>
      v <= 45 ? "Low & clean" : v <= 80 ? "Moderate" : v <= 150 ? "Elevated dust levels" : "High — consider wearing a mask",
  },
  o3: {
    label: "O₃",
    fullName: "Ground-Level Ozone",
    description:
      "Forms when sunlight reacts with urban emissions. Often peaks during warm, sunny afternoons.",
    getStatus: (v) =>
      v <= 60 ? "Low" : v <= 100 ? "Moderate" : "Elevated — avoid heavy afternoon exercise",
  },
  no2: {
    label: "NO₂",
    fullName: "Nitrogen Dioxide",
    description:
      "A reactive gas mainly from traffic and fuel combustion that can aggravate asthma and respiratory issues.",
    getStatus: (v) =>
      v <= 25 ? "Low" : v <= 50 ? "Moderate" : "Elevated traffic emissions",
  },
};

function getUvMeta(uv) {
  if (uv === null || uv === undefined || Number.isNaN(Number(uv))) {
    return {
      label: "--",
      badgeClass: "border-white/15 bg-white/10 text-slate-300",
      tip: "UV index unavailable.",
    };
  }
  const value = Number(uv);
  if (value < 3) {
    return {
      label: "Low",
      badgeClass: "border-emerald-400/35 bg-emerald-400/15 text-emerald-200",
      tip: "Minimal protection needed. Safe for outdoor plans.",
    };
  }
  if (value < 6) {
    return {
      label: "Moderate",
      badgeClass: "border-amber-300/35 bg-amber-400/15 text-amber-200",
      tip: "Wear sunglasses and SPF 30+ sunscreen during midday hours.",
    };
  }
  if (value < 8) {
    return {
      label: "High",
      badgeClass: "border-orange-400/35 bg-orange-400/15 text-orange-200",
      tip: "Seek shade around noon. Use broad-spectrum sunscreen and a hat.",
    };
  }
  if (value < 11) {
    return {
      label: "Very High",
      badgeClass: "border-rose-400/35 bg-rose-500/15 text-rose-200",
      tip: "Avoid prolonged direct sun between 11 AM and 4 PM.",
    };
  }
  return {
    label: "Extreme",
    badgeClass: "border-fuchsia-400/35 bg-fuchsia-500/15 text-fuchsia-200",
    tip: "Take full sun precautions; stay indoors if possible.",
  };
}

function getAqiMeta(index) {
  const map = {
    1: {
      badgeClass: "border-emerald-400/35 bg-emerald-400/15 text-emerald-200",
      tip: "Clean air. Ideal for outdoor exercise and ventilation.",
    },
    2: {
      badgeClass: "border-lime-300/35 bg-lime-400/15 text-lime-200",
      tip: "Air quality is acceptable for most people.",
    },
    3: {
      badgeClass: "border-amber-300/35 bg-amber-400/15 text-amber-200",
      tip: "Sensitive groups should limit prolonged outdoor exertion.",
    },
    4: {
      badgeClass: "border-orange-400/35 bg-orange-400/15 text-orange-200",
      tip: "Consider reducing outdoor activity; wear a mask if needed.",
    },
    5: {
      badgeClass: "border-rose-400/35 bg-rose-500/15 text-rose-200",
      tip: "Health alert: keep windows closed and avoid outdoor exertion.",
    },
  };
  return (
    map[index] || {
      badgeClass: "border-white/15 bg-white/10 text-slate-300",
      tip: "Air quality data unavailable.",
    }
  );
}

export function AirQualityUvPanel({ current, airQuality }) {
  const [selectedPollutant, setSelectedPollutant] = useState(null);

  const uv = current?.uv_index ?? 0;
  const uvPercent = Math.min(100, Math.max(0, (Number(uv) / 11) * 100));
  const uvMeta = getUvMeta(uv);

  const aqiIndex = airQuality?.index;
  const aqiPercent = aqiIndex ? Math.min(100, Math.max(8, (aqiIndex / 5) * 100)) : 0;
  const aqiMeta = getAqiMeta(aqiIndex);

  const pollutants = [
    { key: "pm2_5", value: airQuality?.pm2_5 },
    { key: "pm10", value: airQuality?.pm10 },
    { key: "o3", value: airQuality?.o3 },
    { key: "no2", value: airQuality?.no2 },
  ];

  const activeInfo = selectedPollutant ? POLLUTANT_INFO[selectedPollutant] : null;
  const activeValue = selectedPollutant ? airQuality?.[selectedPollutant] : null;

  return (
    <section
      className="grid grid-cols-1 gap-6 md:grid-cols-2"
      aria-label="UV index and air quality"
    >
      {/* UV Index Card */}
      <div className="glass-card animate-fade-in flex flex-col justify-between p-5 sm:p-6">
        <div>
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Sun className="h-5 w-5 text-amber-300" />
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200">
                UV Index
              </h3>
            </div>
            <span
              className={`rounded-full border px-3 py-0.5 text-xs font-bold ${uvMeta.badgeClass}`}
            >
              {uvMeta.label}
            </span>
          </div>

          <div className="mt-4 flex items-baseline gap-2">
            <span className="tabular-nums text-4xl font-extrabold tracking-tight text-white">
              {Number(uv).toFixed(1)}
            </span>
            <span className="text-xs font-medium text-slate-300">of 11+ scale</span>
          </div>

          {/* Gradient UV scale */}
          <div className="relative mt-5 h-2.5 w-full rounded-full bg-gradient-to-r from-emerald-400 via-amber-400 via-orange-400 to-fuchsia-500">
            <span
              className="absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-slate-950 bg-white shadow-md transition-all duration-500"
              style={{ left: `${uvPercent}%` }}
            />
          </div>
          <div className="mt-2 flex justify-between text-xs font-medium text-slate-400">
            <span>0 Low</span>
            <span>3 Mod</span>
            <span>6 High</span>
            <span>8+ Very High</span>
          </div>
        </div>

        <p className="mt-5 flex items-start gap-2.5 rounded-xl border border-white/[0.08] bg-white/[0.04] px-3.5 py-3 text-sm leading-relaxed text-slate-200">
          <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-sky-300" />
          <span>{uvMeta.tip}</span>
        </p>
      </div>

      {/* Air Quality Card */}
      <div className="glass-card animate-fade-in flex flex-col justify-between p-5 sm:p-6">
        <div>
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Wind className="h-5 w-5 text-teal-300" />
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200">
                Air Quality
              </h3>
            </div>
            <span
              className={`rounded-full border px-3 py-0.5 text-xs font-bold ${aqiMeta.badgeClass}`}
            >
              {airQuality?.label || "Unavailable"}
            </span>
          </div>

          <div className="mt-4 flex items-baseline gap-2">
            <span className="tabular-nums text-4xl font-extrabold tracking-tight text-white">
              {aqiIndex ?? "--"}
            </span>
            <span className="text-xs font-medium text-slate-300">AQI (1–5 scale)</span>
          </div>

          {/* Gradient AQI scale */}
          <div className="relative mt-5 h-2.5 w-full rounded-full bg-gradient-to-r from-emerald-400 via-lime-300 via-amber-400 via-orange-400 to-rose-500">
            {aqiIndex && (
              <span
                className="absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-slate-950 bg-white shadow-md transition-all duration-500"
                style={{ left: `${aqiPercent}%` }}
              />
            )}
          </div>
          <div className="mt-2.5 flex flex-wrap items-center justify-between gap-x-2 gap-y-1 text-xs font-medium text-slate-300">
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              Good
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-lime-300" />
              Fair
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-amber-400" />
              Moderate
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-orange-400" />
              Poor
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-rose-500" />
              Very Poor
            </span>
          </div>

          {/* Clickable Pollutants grid */}
          {airQuality && (
            <>
              <div className="mt-4 flex items-center justify-between text-xs text-slate-400">
                <span>Tap a pollutant for details</span>
                <span className="font-medium">µg/m³</span>
              </div>
              <div className="mt-2 grid grid-cols-2 gap-2.5 sm:grid-cols-4">
                {pollutants.map((p) => {
                  const info = POLLUTANT_INFO[p.key];
                  const isSelected = selectedPollutant === p.key;
                  return (
                    <button
                      key={p.key}
                      type="button"
                      onClick={() => setSelectedPollutant(isSelected ? null : p.key)}
                      aria-expanded={isSelected}
                      className={`rounded-xl border px-2.5 py-2.5 text-center transition-all active:scale-[0.98] ${
                        isSelected
                          ? "border-teal-300/60 bg-teal-400/15 ring-1 ring-teal-300/30"
                          : "border-white/[0.08] bg-white/[0.04] hover:border-white/25 hover:bg-white/[0.09]"
                      }`}
                    >
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-300">
                        {info.label}
                      </p>
                      <p className="tabular-nums mt-1 text-base font-bold text-white">
                        {p.value ?? "--"}
                      </p>
                    </button>
                  );
                })}
              </div>

              {activeInfo && (
                <div className="animate-fade-in mt-3 rounded-xl border border-teal-300/25 bg-slate-950/50 p-3.5 text-sm">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="font-bold text-white">
                        {activeInfo.label} — {activeInfo.fullName}
                      </p>
                      <p className="mt-0.5 text-xs font-semibold text-teal-200">
                        {activeValue ?? "--"} µg/m³ ·{" "}
                        {activeValue !== null && activeValue !== undefined
                          ? activeInfo.getStatus(Number(activeValue))
                          : "No reading"}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setSelectedPollutant(null)}
                      aria-label="Close pollutant details"
                      className="flex h-6 w-6 shrink-0 items-center justify-center rounded-lg text-slate-400 hover:bg-white/10 hover:text-white"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-200">
                    {activeInfo.description}
                  </p>
                </div>
              )}
            </>
          )}
        </div>

        <p className="mt-4 flex items-start gap-2 text-sm leading-relaxed text-slate-200">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-teal-300" />
          <span>{aqiMeta.tip}</span>
        </p>
      </div>
    </section>
  );
}
