import React, { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Activity,
  BookOpenCheck,
  Download,
  FileText,
  History,
  LayoutDashboard,
  LogOut,
  Menu,
  Shield,
  Upload,
  User,
  X,
} from "lucide-react";
import logoImg from "../assets/medilens-logo.jpg";
import { ThemeSwitcher } from "../components/ThemeSwitcher";
import { useAuth } from "../context/AuthContext";
import { useInstallPWA } from "../hooks/useInstallPWA";

const navItems = [
  { to: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { to: "/upload", label: "Upload Report", icon: Upload },
  { to: "/history", label: "History", icon: History },
  { to: "/trends", label: "Trends", icon: Activity },
  { to: "/assistant", label: "Record Guide", icon: BookOpenCheck },
  { to: "/summary", label: "Visit Summary", icon: FileText },
  { to: "/profile", label: "Profile", icon: User },
  { to: "/privacy", label: "Privacy", icon: Shield },
];

const mobileTabItems = [
  { to: "/dashboard", label: "Home", icon: LayoutDashboard },
  { to: "/upload", label: "Upload", icon: Upload },
  { to: "/trends", label: "Trends", icon: Activity },
  { to: "/assistant", label: "Guide", icon: BookOpenCheck },
  { to: "/history", label: "History", icon: History },
];

export const DashboardLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const { canInstall, promptInstall } = useInstallPWA();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  const sidebarContent = (
    <div
      className="flex h-full flex-col"
      style={{ backgroundColor: "var(--sidebar-bg)", color: "var(--sidebar-ink)" }}
    >
      <div className="flex items-center justify-between border-b border-white/10 px-5 py-5">
        <Link to="/dashboard" className="flex items-center gap-2.5" onClick={() => setMobileOpen(false)}>
          <img
            src={logoImg}
            alt="MediLens"
            className="h-9 w-9 rounded-xl object-cover ring-1 ring-white/15"
          />
          <div>
            <p className="font-display text-lg font-bold leading-none text-white">MediLens</p>
            <p className="mt-0.5 text-[11px] text-white/60">Health Records</p>
          </div>
        </Link>
        <button
          onClick={() => setMobileOpen(false)}
          className="rounded-lg p-1 text-white/70 hover:bg-white/10 lg:hidden"
          aria-label="Close menu"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={() => setMobileOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                isActive
                  ? "bg-white/15 text-white shadow-sm"
                  : "text-white/70 hover:bg-white/8 hover:text-white"
              }`
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-white/10 p-4 space-y-3">
        {canInstall && (
          <button
            onClick={promptInstall}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-white/12 px-3 py-2 text-xs font-semibold text-white transition hover:bg-white/20"
          >
            <Download className="h-3.5 w-3.5" />
            Install MediLens App
          </button>
        )}

        <div className="rounded-xl bg-white/8 px-3 py-2.5 text-xs">
          <p className="truncate font-semibold text-white">{user?.full_name}</p>
          <p className="truncate text-white/60">{user?.email}</p>
        </div>

        <button
          onClick={handleLogout}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-white/15 px-3 py-2 text-xs font-semibold text-rose-200 transition hover:bg-rose-500/20"
        >
          <LogOut className="h-3.5 w-3.5" />
          Sign out
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-[var(--bg)] text-[var(--ink)]">
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 lg:block lg:sticky lg:top-0 lg:h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="w-72 max-w-[82vw] shadow-2xl">{sidebarContent}</div>
          <button
            onClick={() => setMobileOpen(false)}
            className="flex-1 bg-black/50 backdrop-blur-[1px]"
            aria-label="Close navigation"
          />
        </div>
      )}

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex items-center justify-between gap-3 border-b border-[var(--border)] bg-[var(--surface)]/90 px-4 py-3 backdrop-blur-md lg:px-8">
          <div className="flex items-center gap-2.5 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-2 text-[var(--ink)] hover:bg-[var(--surface-alt)] lg:hidden"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <img
              src={logoImg}
              alt="MediLens"
              className="h-7 w-7 rounded-lg object-cover lg:hidden"
            />
            <p className="hidden truncate text-xs font-medium text-[var(--muted)] sm:block">
              Informational only — always consult a qualified healthcare professional for medical advice.
            </p>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {canInstall && (
              <button
                onClick={promptInstall}
                className="inline-flex items-center gap-1.5 rounded-full border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 text-xs font-semibold text-[var(--ink)] hover:bg-[var(--surface-alt)] sm:hidden"
                aria-label="Install app"
              >
                <Download className="h-3.5 w-3.5 text-[var(--accent)]" />
              </button>
            )}
            <div className="hidden sm:block">
              <ThemeSwitcher />
            </div>
            <div className="sm:hidden">
              <ThemeSwitcher compact />
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 pb-24 lg:px-8 lg:py-8 lg:pb-10">
          <Outlet />
        </main>

        {/* Mobile Bottom Navigation Bar */}
        <nav className="fixed inset-x-0 bottom-0 z-30 flex items-center justify-around border-t border-[var(--border)] bg-[var(--surface)]/95 px-2 py-2 backdrop-blur-md lg:hidden">
          {mobileTabItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 rounded-xl px-3 py-1 text-[11px] font-medium transition ${
                  isActive
                    ? "text-[var(--accent)]"
                    : "text-[var(--muted)] hover:text-[var(--ink)]"
                }`
              }
            >
              <Icon className="h-5 w-5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>
    </div>
  );
};
