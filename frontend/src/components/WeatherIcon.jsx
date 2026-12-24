import {
  Cloud,
  CloudDrizzle,
  CloudFog,
  CloudLightning,
  CloudMoon,
  CloudRain,
  CloudSnow,
  CloudSun,
  Moon,
  Sun,
} from "lucide-react";

const OPENWEATHER_ICON_URL = "https://openweathermap.org/img/wn";

export function WeatherIcon({
  icon = "01d",
  condition = "Clear",
  className = "w-8 h-8",
  useRemote = false,
}) {
  if (useRemote && icon) {
    return (
      <img
        src={`${OPENWEATHER_ICON_URL}/${icon}@2x.png`}
        alt={condition}
        className={`object-contain drop-shadow-[0_4px_12px_rgba(0,0,0,0.35)] ${className}`}
        loading="lazy"
      />
    );
  }

  const isNight = typeof icon === "string" && icon.endsWith("n");
  const cond = (condition || "").toLowerCase();

  if (cond.includes("thunder") || icon.startsWith("11")) {
    return <CloudLightning className={`text-amber-300 drop-shadow-[0_0_12px_rgba(252,211,77,0.45)] ${className}`} />;
  }
  if (cond.includes("drizzle") || icon.startsWith("09")) {
    return <CloudDrizzle className={`text-cyan-300 ${className}`} />;
  }
  if (cond.includes("rain") || icon.startsWith("10")) {
    return <CloudRain className={`text-sky-300 drop-shadow-[0_0_10px_rgba(125,211,252,0.35)] ${className}`} />;
  }
  if (cond.includes("snow") || icon.startsWith("13")) {
    return <CloudSnow className={`text-sky-100 drop-shadow-[0_0_10px_rgba(224,242,254,0.4)] ${className}`} />;
  }
  if (
    cond.includes("mist") ||
    cond.includes("fog") ||
    cond.includes("haze") ||
    cond.includes("smoke") ||
    icon.startsWith("50")
  ) {
    return <CloudFog className={`text-slate-300 ${className}`} />;
  }
  if (icon.startsWith("02")) {
    return isNight ? (
      <CloudMoon className={`text-indigo-200 ${className}`} />
    ) : (
      <CloudSun className={`text-amber-200 ${className}`} />
    );
  }
  if (cond.includes("cloud") || icon.startsWith("03") || icon.startsWith("04")) {
    return <Cloud className={`text-slate-200 ${className}`} />;
  }
  return isNight ? (
    <Moon className={`text-indigo-200 drop-shadow-[0_0_12px_rgba(199,210,254,0.4)] ${className}`} />
  ) : (
    <Sun className={`text-amber-300 drop-shadow-[0_0_16px_rgba(252,211,77,0.55)] ${className}`} />
  );
}
