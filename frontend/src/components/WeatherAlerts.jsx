import { AlertTriangle, CloudLightning, Flame, Snowflake, Sun, Wind } from "lucide-react";
import { formatTemp, formatWind } from "../utils/weatherUtils";

/**
 * Derive real weather advisories strictly from live API values.
 * Returns null if no threshold is crossed (never shows fake alerts).
 */
function buildAlerts(weather, units) {
  const alerts = [];
  const current = weather?.current;
  const aqi = weather?.air_quality;
  const hourly = weather?.hourly || [];
  if (!current) return alerts;

  const isImperial = units === "imperial";
  const tempC = isImperial ? ((current.temp - 32) * 5) / 9 : current.temp;
  const windMs = isImperial ? current.wind_speed / 2.23694 : current.wind_speed;

  // Thunderstorm / heavy rain warning
  const condLower = (current.condition || "").toLowerCase();
  const descLower = (current.description || "").toLowerCase();
  const maxHourlyPop = hourly.reduce((max, h) => Math.max(max, Number(h.pop || 0)), 0);

  if (condLower === "thunderstorm") {
    alerts.push({
      id: "thunderstorm",
      severity: "high",
      icon: CloudLightning,
      title: "Thunderstorm Warning",
      message: "Active thunderstorm conditions reported. Avoid open areas and seek shelter indoors.",
    });
  } else if (descLower.includes("heavy") || descLower.includes("violent") || maxHourlyPop >= 80) {
    alerts.push({
      id: "heavy-rain",
      severity: "moderate",
      icon: CloudLightning,
      title: "Heavy Rain Advisory",
      message:
        maxHourlyPop >= 80
          ? `Up to ${maxHourlyPop}% precipitation probability in the next 24 hours. Plan outdoor travel accordingly.`
          : "Heavy rainfall reported currently. Expect slippery roads and reduced visibility.",
    });
  }

  // Extreme temperature warnings
  if (tempC >= 38) {
    alerts.push({
      id: "extreme-heat",
      severity: "high",
      icon: Flame,
      title: "Extreme Heat Warning",
      message: `Current temperature is ${formatTemp(current.temp, units)}. Stay hydrated and limit strenuous midday outdoor activity.`,
    });
  } else if (tempC <= 2) {
    alerts.push({
      id: "extreme-cold",
      severity: "moderate",
      icon: Snowflake,
      title: "Cold Weather Advisory",
      message: `Current temperature is ${formatTemp(current.temp, units)}. Dress in warm layers and watch for icy surfaces.`,
    });
  }

  // High UV exposure warning
  if (Number(current.uv_index ?? 0) >= 8) {
    alerts.push({
      id: "high-uv",
      severity: "moderate",
      icon: Sun,
      title: "High UV Exposure Warning",
      message: `UV index is ${Number(current.uv_index).toFixed(1)} (Very High). Use SPF 30+ sunscreen, sunglasses, and shade.`,
    });
  }

  // Strong wind warning (>= 14 m/s ≈ 50 km/h)
  if (windMs >= 14) {
    alerts.push({
      id: "strong-wind",
      severity: "moderate",
      icon: Wind,
      title: "Strong Wind Advisory",
      message: `Sustained wind speed is ${formatWind(current.wind_speed, units)}. Secure loose outdoor items.`,
    });
  }

  // Poor air quality warning (AQI 4–5 on 1–5 scale)
  if (aqi && Number(aqi.index) >= 4) {
    alerts.push({
      id: "poor-aqi",
      severity: Number(aqi.index) >= 5 ? "high" : "moderate",
      icon: AlertTriangle,
      title: `Air Quality Alert — ${aqi.label}`,
      message: `AQI is ${aqi.index}/5 (PM2.5: ${aqi.pm2_5} µg/m³). Sensitive groups should limit prolonged outdoor exertion.`,
    });
  }

  return alerts;
}

export function WeatherAlerts({ weather, units }) {
  const alerts = buildAlerts(weather, units);
  if (!alerts.length) return null;

  return (
    <section
      className="space-y-3"
      aria-label="Active weather alerts"
      role="status"
    >
      {alerts.map((alert) => {
        const Icon = alert.icon;
        const isHigh = alert.severity === "high";
        return (
          <div
            key={alert.id}
            className={`animate-fade-in flex items-start gap-3.5 rounded-2xl border px-4 py-3.5 backdrop-blur-xl ${
              isHigh
                ? "border-rose-400/40 bg-rose-500/15 text-rose-50"
                : "border-amber-300/35 bg-amber-400/12 text-amber-50"
            }`}
          >
            <div
              className={`mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${
                isHigh ? "bg-rose-500/25 text-rose-200" : "bg-amber-400/20 text-amber-200"
              }`}
            >
              <Icon className="h-5 w-5" />
            </div>
            <div className="min-w-0">
              <p className="text-sm font-bold tracking-tight">{alert.title}</p>
              <p className="mt-0.5 text-sm leading-relaxed opacity-90">
                {alert.message}
              </p>
            </div>
          </div>
        );
      })}
    </section>
  );
}
