import { History, MapPin, Trash2, X } from "lucide-react";
import { convertCelsius, formatTemp } from "../utils/weatherUtils";

export function RecentSearches({
  history = [],
  units,
  onSelectCity,
  onDeleteItem,
  onClearAll,
  isClearing,
}) {
  if (!history.length) return null;

  return (
    <section
      className="glass-card animate-fade-in flex h-full flex-col p-5 sm:p-6"
      aria-label="Recent searched cities"
    >
      <div className="mb-4 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <History className="h-5 w-5 text-sky-300" />
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200">
            Recent Searches
          </h3>
        </div>
        <button
          type="button"
          onClick={onClearAll}
          disabled={isClearing}
          className="inline-flex items-center gap-1.5 rounded-xl border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs font-semibold text-slate-300 transition-colors hover:border-rose-400/30 hover:bg-rose-500/15 hover:text-rose-200 disabled:opacity-50"
        >
          <Trash2 className="h-3.5 w-3.5" />
          Clear
        </button>
      </div>

      <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {history.map((entry) => {
          const displayTemp = convertCelsius(entry.temp_c, units);
          return (
            <li key={entry.id}>
              <div className="group flex items-center justify-between gap-3 rounded-2xl border border-white/10 bg-white/[0.05] px-4 py-3 transition-all hover:border-sky-400/40 hover:bg-white/[0.1]">
                <button
                  type="button"
                  onClick={() => onSelectCity(entry.city_name)}
                  className="flex min-w-0 flex-1 items-center justify-between gap-3 text-left"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-sky-400/10 text-sky-300 ring-1 ring-white/10 transition-colors group-hover:bg-sky-400/20">
                      <MapPin className="h-4 w-4" />
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="truncate text-sm font-bold text-white sm:text-base">
                          {entry.city_name}
                        </span>
                        {entry.country && (
                          <span className="rounded-md bg-white/10 px-1.5 py-0.5 text-[11px] font-semibold uppercase text-slate-300">
                            {entry.country}
                          </span>
                        )}
                      </div>
                      {entry.condition && (
                        <p className="truncate text-xs text-slate-300">
                          {entry.condition}
                        </p>
                      )}
                    </div>
                  </div>

                  {displayTemp !== null && (
                    <span className="tabular-nums shrink-0 text-base font-bold text-sky-300 sm:text-lg">
                      {formatTemp(displayTemp, units, false)}
                    </span>
                  )}
                </button>

                <button
                  type="button"
                  onClick={() => onDeleteItem(entry.id)}
                  aria-label={`Remove ${entry.city_name} from search history`}
                  title="Remove from history"
                  className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl text-slate-400 transition-colors hover:bg-rose-500/20 hover:text-rose-200"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
