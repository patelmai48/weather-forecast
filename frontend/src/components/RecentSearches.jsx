import { History, Trash2, X } from "lucide-react";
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
      className="glass-card animate-fade-in p-5 sm:p-6"
      aria-label="Recent searched cities"
    >
      <div className="mb-3.5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <History className="h-4 w-4 text-sky-300" />
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
            Recent Searches
          </h3>
        </div>
        <button
          type="button"
          onClick={onClearAll}
          disabled={isClearing}
          className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-[11px] font-semibold text-slate-400 transition-colors hover:bg-white/10 hover:text-rose-300 disabled:opacity-50"
        >
          <Trash2 className="h-3 w-3" />
          Clear
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {history.map((entry) => {
          const displayTemp = convertCelsius(entry.temp_c, units);
          return (
            <div
              key={entry.id}
              className="group inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.05] pl-3 pr-1.5 py-1.5 text-xs font-medium text-slate-200 transition-all hover:border-sky-400/40 hover:bg-white/[0.1]"
            >
              <button
                type="button"
                onClick={() => onSelectCity(entry.city_name)}
                className="flex items-center gap-1.5 text-left"
              >
                <span className="font-semibold text-white">{entry.city_name}</span>
                {displayTemp !== null && (
                  <span className="tabular-nums text-sky-300">
                    {formatTemp(displayTemp, units, false)}
                  </span>
                )}
              </button>
              <button
                type="button"
                onClick={() => onDeleteItem(entry.id)}
                aria-label={`Remove ${entry.city_name} from search history`}
                className="flex h-5 w-5 items-center justify-center rounded-full text-slate-400 transition-colors hover:bg-white/15 hover:text-white"
              >
                <X className="h-3 w-3" />
              </button>
            </div>
          );
        })}
      </div>
    </section>
  );
}
