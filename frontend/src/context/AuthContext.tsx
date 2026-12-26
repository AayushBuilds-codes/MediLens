import React, { createContext, useContext, useEffect, useState } from "react";
import { api } from "../services/api";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  preferred_language: string;
  is_active: boolean;
  created_at: string;
}

interface AuthContextValue {
  user: UserProfile | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  loginWithGoogle: (idToken: string) => Promise<void>;
  loginWithFirebase: (idToken: string) => Promise<void>;
  register: (fullName: string, email: string, password: string, language: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshProfile = async () => {
    const token = localStorage.getItem("medilens_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const { data } = await api.get<UserProfile>("/auth/profile");
      setUser(data);
    } catch {
      localStorage.removeItem("medilens_access_token");
      localStorage.removeItem("medilens_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshProfile();
  }, []);

  const login = async (email: string, password: string) => {
    const { data } = await api.post("/auth/login", { email, password });
    localStorage.setItem("medilens_access_token", data.access_token);
    localStorage.setItem("medilens_refresh_token", data.refresh_token);
    await refreshProfile();
  };

  const loginWithGoogle = async (idToken: string) => {
    const { data } = await api.post("/auth/google", { id_token: idToken });
    localStorage.setItem("medilens_access_token", data.access_token);
    localStorage.setItem("medilens_refresh_token", data.refresh_token);
    await refreshProfile();
  };

  const loginWithFirebase = async (idToken: string) => {
    const { data } = await api.post("/auth/firebase", { id_token: idToken });
    localStorage.setItem("medilens_access_token", data.access_token);
    localStorage.setItem("medilens_refresh_token", data.refresh_token);
    await refreshProfile();
  };

  const register = async (fullName: string, email: string, password: string, language: string) => {
    await api.post("/auth/register", {
      full_name: fullName,
      email,
      password,
      preferred_language: language,
    });
    await login(email, password);
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch {
      // Ignore network errors on logout
    }
    localStorage.removeItem("medilens_access_token");
    localStorage.removeItem("medilens_refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, loginWithGoogle, loginWithFirebase, register, logout, refreshProfile }}>
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
