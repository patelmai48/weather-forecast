import { useEffect, useRef, useState } from "react";
import { Loader2, MapPin, Search, X } from "lucide-react";
import { useCitySearch } from "../hooks/useWeather";

export function SearchBar({ onSelectCity }) {
  const [input, setInput] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const wrapperRef = useRef(null);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(input.trim()), 250);
    return () => clearTimeout(timer);
  }, [input]);

  useEffect(() => {
    const handleOutside = (event) => {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleOutside);
    return () => document.removeEventListener("mousedown", handleOutside);
  }, []);

  const { data, isFetching } = useCitySearch(debouncedQuery);
  const suggestions = data?.results ?? [];

  const submitCity = (cityName) => {
    const clean = cityName.trim();
    if (!clean) return;
    onSelectCity(clean);
    setInput("");
    setDebouncedQuery("");
    setIsOpen(false);
    setActiveIndex(-1);
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    if (activeIndex >= 0 && suggestions[activeIndex]) {
      submitCity(suggestions[activeIndex].name);
    } else {
      submitCity(input);
    }
  };

  const handleKeyDown = (event) => {
    if (!isOpen || suggestions.length === 0) return;
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActiveIndex((prev) => (prev + 1) % suggestions.length);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActiveIndex((prev) => (prev - 1 + suggestions.length) % suggestions.length);
    } else if (event.key === "Escape") {
      setIsOpen(false);
      setActiveIndex(-1);
    }
  };

  return (
    <div ref={wrapperRef} className="relative w-full">
      <form onSubmit={handleSubmit} className="relative flex items-center" role="search">
        <Search className="pointer-events-none absolute left-3.5 h-4 w-4 text-slate-400" />
        <input
          type="text"
          value={input}
          onChange={(e) => {
            setInput(e.target.value);
            setIsOpen(true);
            setActiveIndex(-1);
          }}
          onFocus={() => setIsOpen(true)}
          onKeyDown={handleKeyDown}
          placeholder="Search city (e.g. London, Tokyo, Mumbai)…"
          aria-label="Search for a city"
          className="h-11 w-full rounded-2xl border border-white/10 bg-slate-950/55 pl-10 pr-24 text-sm text-white placeholder-slate-400 outline-none backdrop-blur-md transition-all focus:border-sky-400/60 focus:bg-slate-950/75 focus:ring-2 focus:ring-sky-400/20"
        />

        {input && (
          <button
            type="button"
            onClick={() => {
              setInput("");
              setDebouncedQuery("");
              setActiveIndex(-1);
            }}
            aria-label="Clear search"
            className="absolute right-[4.5rem] flex h-6 w-6 items-center justify-center rounded-full text-slate-400 transition-colors hover:bg-white/10 hover:text-white"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}

        <button
          type="submit"
          disabled={!input.trim()}
          className="absolute right-1.5 h-8 rounded-xl bg-sky-400 px-3 text-xs font-bold text-slate-950 transition-all hover:bg-sky-300 disabled:cursor-not-allowed disabled:bg-white/10 disabled:text-slate-400"
        >
          Search
        </button>
      </form>

      {/* Autocomplete dropdown */}
      {isOpen && debouncedQuery.length >= 2 && (
        <div
          className="absolute left-0 right-0 top-[calc(100%+8px)] z-50 overflow-hidden rounded-2xl border border-white/15 bg-slate-900/95 shadow-2xl backdrop-blur-2xl"
          role="listbox"
        >
          {isFetching && suggestions.length === 0 ? (
            <div className="flex items-center gap-2 px-4 py-3 text-sm text-slate-300">
              <Loader2 className="h-4 w-4 animate-spin text-sky-300" />
              Searching cities…
            </div>
          ) : suggestions.length > 0 ? (
            <ul className="divide-y divide-white/5 py-1">
              {suggestions.map((item, idx) => (
                <li key={`${item.name}-${item.country}-${item.lat}-${item.lon}`}>
                  <button
                    type="button"
                    role="option"
                    aria-selected={idx === activeIndex}
                    onClick={() => submitCity(item.name)}
                    className={`flex w-full items-center justify-between px-4 py-2.5 text-left text-sm transition-colors ${
                      idx === activeIndex
                        ? "bg-sky-400/20 text-white"
                        : "text-slate-200 hover:bg-white/10"
                    }`}
                  >
                    <span className="flex items-center gap-2.5">
                      <MapPin className="h-4 w-4 shrink-0 text-sky-300" />
                      <span className="font-medium">{item.name}</span>
                      {item.state && (
                        <span className="text-xs text-slate-400">{item.state}</span>
                      )}
                    </span>
                    <span className="rounded-md bg-white/10 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-slate-300">
                      {item.country}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <div className="px-4 py-3 text-xs text-slate-400">
              No autocomplete matches. Press <span className="font-semibold text-slate-200">Enter</span> to search &ldquo;{debouncedQuery}&rdquo; directly.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
