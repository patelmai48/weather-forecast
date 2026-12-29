import { MapPin, Star, Trash2 } from "lucide-react";

export function FavoritesPanel({
  favorites = [],
  isLoading,
  activeCity,
  onSelectCity,
  onRemoveFavorite,
}) {
  return (
    <section
      className="glass-card animate-fade-in flex h-full flex-col p-5 sm:p-6"
      aria-label="Favourite cities"
    >
      <div className="mb-3.5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Star className="h-4 w-4 fill-amber-300 text-amber-300" />
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
            Favourites
          </h3>
        </div>
        <span className="rounded-full bg-white/10 px-2 py-0.5 text-[11px] font-semibold text-slate-300">
          {favorites.length}
        </span>
      </div>

      {isLoading ? (
        <div className="space-y-2">
          {[1, 2].map((idx) => (
            <div key={idx} className="h-11 animate-pulse rounded-2xl bg-white/[0.06]" />
          ))}
        </div>
      ) : favorites.length === 0 ? (
        <div className="flex flex-1 flex-col items-center justify-center rounded-2xl border border-dashed border-white/15 bg-white/[0.02] px-4 py-8 text-center">
          <Star className="mx-auto mb-2.5 h-6 w-6 text-slate-500" />
          <p className="text-sm font-semibold text-slate-200">No favourite cities yet</p>
          <p className="mt-1 text-xs text-slate-400">
            Click the star on any city to pin it here.
          </p>
        </div>
      ) : (
        <ul className="space-y-2">
          {favorites.map((fav) => {
            const isActive =
              activeCity && fav.city_name.toLowerCase() === activeCity.toLowerCase();

            return (
              <li key={fav.id}>
                <div
                  className={`group flex items-center justify-between rounded-2xl border px-3.5 py-2.5 transition-all ${
                    isActive
                      ? "border-sky-400/50 bg-sky-400/15 text-white"
                      : "border-white/10 bg-white/[0.04] text-slate-200 hover:border-white/20 hover:bg-white/[0.08]"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => onSelectCity(fav.city_name)}
                    className="flex min-w-0 flex-1 items-center gap-2.5 text-left"
                  >
                    <MapPin
                      className={`h-4 w-4 shrink-0 ${
                        isActive ? "text-sky-300" : "text-slate-400 group-hover:text-sky-300"
                      }`}
                    />
                    <span className="truncate text-sm font-semibold">{fav.city_name}</span>
                    {fav.country && (
                      <span className="rounded-md bg-white/10 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-300">
                        {fav.country}
                      </span>
                    )}
                  </button>

                  <button
                    type="button"
                    onClick={() => onRemoveFavorite(fav.id)}
                    aria-label={`Remove ${fav.city_name} from favourites`}
                    title="Remove from favourites"
                    className="ml-2 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-rose-500/20 hover:text-rose-300"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
