export const FEATURED_CITIES = [
  { name: "London", country: "GB" },
  { name: "Tokyo", country: "JP" },
  { name: "New York", country: "US" },
  { name: "Mumbai", country: "IN" },
  { name: "Paris", country: "FR" },
  { name: "Sydney", country: "AU" },
];

export function formatTemp(value, units = "metric", withSymbol = true) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "--";
  }
  const rounded = Math.round(Number(value));
  if (!withSymbol) return `${rounded}°`;
  return `${rounded}°${units === "imperial" ? "F" : "C"}`;
}

export function formatWind(speed, units = "metric") {
  if (speed === null || speed === undefined || Number.isNaN(Number(speed))) {
    return "--";
  }
  if (units === "imperial") {
    return `${Number(speed).toFixed(1)} mph`;
  }
  return `${(Number(speed) * 3.6).toFixed(1)} km/h`;
}

export function getWindDirection(deg) {
  if (deg === null || deg === undefined || Number.isNaN(Number(deg))) return "";
  const directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
  return directions[Math.round(Number(deg) / 45) % 8];
}

export function formatVisibility(meters, units = "metric") {
  if (meters === null || meters === undefined) return "--";
  if (units === "imperial") {
    return `${(meters / 1609.34).toFixed(1)} mi`;
  }
  return `${(meters / 1000).toFixed(1)} km`;
}

export function formatCityClock(unixSeconds, tzOffsetSeconds = 0, options = {}) {
  if (!unixSeconds) return "--";
  const shifted = new Date((unixSeconds + tzOffsetSeconds) * 1000);
  return new Intl.DateTimeFormat("en-US", {
    timeZone: "UTC",
    ...options,
  }).format(shifted);
}

export function formatTimeAtOffset(unixSeconds, tzOffsetSeconds = 0) {
  return formatCityClock(unixSeconds, tzOffsetSeconds, {
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
  });
}

export function formatDateAtOffset(unixSeconds, tzOffsetSeconds = 0) {
  return formatCityClock(unixSeconds, tzOffsetSeconds, {
    weekday: "long",
    month: "short",
    day: "numeric",
  });
}

export function capitalize(text = "") {
  if (!text) return "";
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function getAtmosphericTheme(condition = "", icon = "") {
  const isNight = typeof icon === "string" && icon.endsWith("n");
  const normalized = condition.toLowerCase();

  if (normalized.includes("thunder")) {
    return {
      bg: "from-[#11152c] via-[#1c2345] to-[#0a0f1f]",
      orb1: "bg-indigo-500/25",
      orb2: "bg-purple-600/20",
      accent: "text-violet-300",
    };
  }
  if (normalized.includes("rain") || normalized.includes("drizzle")) {
    return {
      bg: "from-[#0c1d2e] via-[#142c40] to-[#07111d]",
      orb1: "bg-cyan-500/20",
      orb2: "bg-blue-600/20",
      accent: "text-cyan-300",
    };
  }
  if (normalized.includes("snow")) {
    return {
      bg: "from-[#182738] via-[#243952] to-[#0d1826]",
      orb1: "bg-sky-200/20",
      orb2: "bg-blue-300/15",
      accent: "text-sky-200",
    };
  }
  if (normalized.includes("mist") || normalized.includes("fog") || normalized.includes("haze")) {
    return {
      bg: "from-[#1e2636] via-[#2c3445] to-[#0f141f]",
      orb1: "bg-amber-300/15",
      orb2: "bg-slate-400/20",
      accent: "text-amber-200",
    };
  }
  if (normalized.includes("clear")) {
    if (isNight) {
      return {
        bg: "from-[#091229] via-[#11224a] to-[#060b1a]",
        orb1: "bg-indigo-400/20",
        orb2: "bg-sky-500/20",
        accent: "text-sky-300",
      };
    }
    return {
      bg: "from-[#0d2d4f] via-[#16416b] to-[#091829]",
      orb1: "bg-amber-400/25",
      orb2: "bg-sky-400/25",
      accent: "text-amber-300",
    };
  }
  // Clouds / default
  return isNight
    ? {
        bg: "from-[#0e1628] via-[#18233a] to-[#080d18]",
        orb1: "bg-slate-400/15",
        orb2: "bg-sky-600/15",
        accent: "text-sky-300",
      }
    : {
        bg: "from-[#102033] via-[#1b314c] to-[#0b1320]",
        orb1: "bg-sky-400/20",
        orb2: "bg-indigo-500/15",
        accent: "text-sky-300",
      };
}

export function getHumidityLabel(humidity) {
  if (humidity < 30) return "Dry";
  if (humidity < 60) return "Comfortable";
  if (humidity < 80) return "Humid";
  return "Very humid";
}

export function getPressureLabel(pressure) {
  if (pressure < 1005) return "Low pressure";
  if (pressure <= 1020) return "Normal";
  return "High pressure";
}

export function convertCelsius(tempC, units = "metric") {
  if (tempC === null || tempC === undefined || Number.isNaN(Number(tempC))) return null;
  return units === "imperial" ? (Number(tempC) * 9) / 5 + 32 : Number(tempC);
}
