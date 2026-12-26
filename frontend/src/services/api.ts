import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

export const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("medilens_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (err) => {
    const original = err.config;
    if (err.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem("medilens_refresh_token");
      if (refresh) {
        try {
          const r = await axios.post(`${API_BASE}/auth/refresh`, { refresh_token: refresh });
          localStorage.setItem("medilens_access_token", r.data.access_token);
          localStorage.setItem("medilens_refresh_token", r.data.refresh_token);
          original.headers.Authorization = `Bearer ${r.data.access_token}`;
          return api(original);
        } catch {
          localStorage.removeItem("medilens_access_token");
          localStorage.removeItem("medilens_refresh_token");
        }
      }
    }
    return Promise.reject(err);
  }
);
