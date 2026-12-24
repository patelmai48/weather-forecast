const API_BASE = (import.meta.env.VITE_API_BASE_URL || "/api").replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(message, status, code) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  let response;

  try {
    response = await fetch(url, {
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      ...options,
    });
  } catch {
    throw new ApiError(
      "Unable to reach the weather API server. Make sure the Flask backend is running.",
      0,
      "NETWORK_ERROR"
    );
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    throw new ApiError(
      data?.error || `Request failed with status ${response.status}.`,
      response.status,
      data?.code || "API_ERROR"
    );
  }

  return data;
}

export const weatherApi = {
  getHealth: () => request("/health"),

  getWeatherByCity: (city, units = "metric") =>
    request(`/weather?city=${encodeURIComponent(city)}&units=${encodeURIComponent(units)}`),

  getWeatherByCoords: (lat, lon, units = "metric") =>
    request(
      `/weather/coords?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&units=${encodeURIComponent(units)}`
    ),

  searchCities: (query, limit = 6) =>
    request(`/cities/search?q=${encodeURIComponent(query)}&limit=${limit}`),

  getFavorites: () => request("/favorites"),

  addFavorite: (payload) =>
    request("/favorites", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  deleteFavorite: (id) =>
    request(`/favorites/${id}`, {
      method: "DELETE",
    }),

  getHistory: (limit = 8) => request(`/history?limit=${limit}`),

  deleteHistoryItem: (id) =>
    request(`/history/${id}`, {
      method: "DELETE",
    }),

  clearHistory: () =>
    request("/history", {
      method: "DELETE",
    }),
};
