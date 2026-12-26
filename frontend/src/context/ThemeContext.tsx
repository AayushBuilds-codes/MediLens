import React, { createContext, useContext, useEffect, useState } from "react";

export type MediLensTheme = "daylight" | "obsidian" | "coastal";

export const THEME_OPTIONS: { id: MediLensTheme; label: string; swatch: string; metaColor: string }[] = [
  { id: "daylight", label: "Paper", swatch: "#0f5c4d", metaColor: "#f8f7f3" },
  { id: "obsidian", label: "Dusk", swatch: "#3fb69a", metaColor: "#121716" },
  { id: "coastal", label: "Calm", swatch: "#1b5e73", metaColor: "#f1f5f7" },
];

interface ThemeContextValue {
  theme: MediLensTheme;
  setTheme: (theme: MediLensTheme) => void;
}

const ThemeContext = createContext<ThemeContextValue | null>(null);

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<MediLensTheme>(() => {
    const saved = localStorage.getItem("medilens_theme") as MediLensTheme | null;
    if (saved === "daylight" || saved === "obsidian" || saved === "coastal") return saved;
    return "daylight";
  });

  useEffect(() => {
    const root = document.documentElement;
    root.setAttribute("data-theme", theme);
    root.classList.toggle("dark", theme === "obsidian");
    localStorage.setItem("medilens_theme", theme);

    const opt = THEME_OPTIONS.find((t) => t.id === theme);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta && opt) meta.setAttribute("content", opt.metaColor);
  }, [theme]);

  return <ThemeContext.Provider value={{ theme, setTheme }}>{children}</ThemeContext.Provider>;
};

export function useTheme(): ThemeContextValue {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error("useTheme must be used within ThemeProvider");
  return ctx;
}
