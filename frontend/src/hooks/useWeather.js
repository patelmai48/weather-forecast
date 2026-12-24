import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { weatherApi } from "../api/weatherApi";

export const queryKeys = {
  health: ["health"],
  weather: (location, units) => ["weather", location, units],
  citySearch: (query) => ["citySearch", query],
  favorites: ["favorites"],
  history: ["history"],
};

export function useHealth() {
  return useQuery({
    queryKey: queryKeys.health,
    queryFn: weatherApi.getHealth,
    staleTime: 60 * 1000,
    retry: 1,
  });
}

export function useWeatherQuery(location, units) {
  const queryClient = useQueryClient();

  return useQuery({
    queryKey: queryKeys.weather(location, units),
    enabled: Boolean(location),
    queryFn: async () => {
      const data =
        location.type === "coords"
          ? await weatherApi.getWeatherByCoords(location.lat, location.lon, units)
          : await weatherApi.getWeatherByCity(location.city, units);

      // Keep search history fresh after a successful lookup
      queryClient.invalidateQueries({ queryKey: queryKeys.history });
      return data;
    },
    staleTime: 5 * 60 * 1000,
    placeholderData: (previousData) => previousData,
  });
}

export function useCitySearch(query) {
  const trimmed = query.trim();
  return useQuery({
    queryKey: queryKeys.citySearch(trimmed),
    enabled: trimmed.length >= 2,
    queryFn: () => weatherApi.searchCities(trimmed, 6),
    staleTime: 10 * 60 * 1000,
  });
}

export function useFavorites() {
  return useQuery({
    queryKey: queryKeys.favorites,
    queryFn: weatherApi.getFavorites,
    select: (data) => data?.favorites ?? [],
  });
}

export function useAddFavorite() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload) => weatherApi.addFavorite(payload),
    onSuccess: (data) => {
      if (data?.favorite) {
        queryClient.setQueryData(queryKeys.favorites, (old) => {
          const prev = old?.favorites ?? [];
          if (prev.some((item) => item.id === data.favorite.id)) return old;
          return { favorites: [data.favorite, ...prev] };
        });
      }
      queryClient.invalidateQueries({ queryKey: queryKeys.favorites });
    },
  });
}

export function useDeleteFavorite() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id) => weatherApi.deleteFavorite(id),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: queryKeys.favorites });
      const previous = queryClient.getQueryData(queryKeys.favorites);
      queryClient.setQueryData(queryKeys.favorites, (old) => ({
        favorites: (old?.favorites ?? []).filter((item) => item.id !== id),
      }));
      return { previous };
    },
    onError: (_err, _id, context) => {
      if (context?.previous) {
        queryClient.setQueryData(queryKeys.favorites, context.previous);
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.favorites });
    },
  });
}

export function useHistory(limit = 8) {
  return useQuery({
    queryKey: queryKeys.history,
    queryFn: () => weatherApi.getHistory(limit),
    select: (data) => data?.history ?? [],
  });
}

export function useClearHistory() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: weatherApi.clearHistory,
    onSuccess: () => {
      queryClient.setQueryData(queryKeys.history, { history: [] });
    },
  });
}

export function useDeleteHistoryItem() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id) => weatherApi.deleteHistoryItem(id),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: queryKeys.history });
      const previous = queryClient.getQueryData(queryKeys.history);
      queryClient.setQueryData(queryKeys.history, (old) => ({
        history: (old?.history ?? []).filter((item) => item.id !== id),
      }));
      return { previous };
    },
    onError: (_err, _id, context) => {
      if (context?.previous) {
        queryClient.setQueryData(queryKeys.history, context.previous);
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.history });
    },
  });
}
