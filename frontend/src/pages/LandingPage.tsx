import React from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BookOpenCheck,
  Download,
  FileCheck2,
  FileText,
  Languages,
  Lock,
  ShieldCheck,
  Upload,
} from "lucide-react";
import heroBg from "../assets/medilens-hero-bg.jpg";
import logoImg from "../assets/medilens-logo.jpg";
import { ThemeSwitcher } from "../components/ThemeSwitcher";
import { useAuth } from "../context/AuthContext";
import { useInstallPWA } from "../hooks/useInstallPWA";

const features = [
  {
    icon: Upload,
    title: "Private Report Vault",
    desc: "Store PDF, JPG, and PNG lab reports safely under your own account with automatic duplicate detection.",
  },
  {
    icon: FileCheck2,
    title: "Clear Range Comparison",
    desc: "Every measured value is shown beside the exact reference range printed on your original laboratory report.",
  },
  {
    icon: BookOpenCheck,
    title: "Record Guide (EN / HI)",
    desc: "Look up plain-language explanations and past values in English or Hindi, linked directly to the source page.",
  },
  {
    icon: Activity,
    title: "Trends & Visit Summaries",
    desc: "Follow compatible measurements over time and download clean, printable summaries before your appointment.",
  },
];

const steps = [
  {
    num: "01",
    title: "Add your lab report",
    desc: "Upload a PDF or scan from your phone or computer into your private workspace.",
  },
  {
    num: "02",
    title: "Review organized values",
    desc: "Check extracted results, units, and printed reference ranges — edit any entry anytime.",
  },
  {
    num: "03",
    title: "Track & prepare for visits",
    desc: "Compare past records, read plain-language notes, and download a neat visit summary.",
  },
];

export const LandingPage: React.FC = () => {
  const { user } = useAuth();
  const { canInstall, promptInstall } = useInstallPWA();

  return (
    <div className="min-h-screen bg-[var(--bg)] text-[var(--ink)]">
      {/* Navbar */}
      <header className="sticky top-0 z-30 border-b border-[var(--border)] bg-[var(--surface)]/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3.5 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5">
            <img
              src={logoImg}
              alt="MediLens logo"
              className="h-9 w-9 rounded-xl object-cover shadow-sm ring-1 ring-black/10"
            />
            <span className="font-display text-xl font-bold tracking-tight">MediLens</span>
          </Link>

          <div className="flex items-center gap-2 sm:gap-3">
            <div className="hidden sm:block">
              <ThemeSwitcher />
            </div>
            <div className="sm:hidden">
              <ThemeSwitcher compact />
            </div>
            {canInstall && (
              <button
                onClick={promptInstall}
                className="hidden items-center gap-1.5 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 text-xs font-semibold text-[var(--ink)] transition hover:bg-[var(--surface-alt)] md:inline-flex"
              >
                <Download className="h-3.5 w-3.5 text-[var(--accent)]" />
                Install App
              </button>
            )}
            {user ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-1.5 rounded-lg bg-[var(--accent)] px-3.5 py-2 text-sm font-semibold text-[var(--accent-fg)] shadow-sm transition hover:bg-[var(--accent-hover)] sm:px-4"
              >
                <span>Open Dashboard</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="hidden rounded-lg px-3.5 py-2 text-sm font-medium text-[var(--ink)] transition hover:bg-[var(--surface-alt)] sm:inline-block"
                >
                  Sign in
                </Link>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[var(--accent)] px-3.5 py-2 text-sm font-semibold text-[var(--accent-fg)] shadow-sm transition hover:bg-[var(--accent-hover)] sm:px-4"
                >
                  <span>Start</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Full-bleed Background Image Hero with Text Overlay */}
      <section className="relative overflow-hidden border-b border-[var(--border)]">
        <img
          src={heroBg}
          alt="Calm sunlit wellness desk with neatly organized frosted health folders and eucalyptus"
          className="absolute inset-0 h-full w-full object-cover object-center"
        />
        {/* Theme-aware readability scrim so overlaid text is crisp on mobile & desktop */}
        <div
          className="absolute inset-0"
          style={{
            background:
              "linear-gradient(100deg, rgba(16, 30, 27, 0.86) 0%, rgba(16, 30, 27, 0.72) 48%, rgba(16, 30, 27, 0.25) 100%)",
          }}
        />

        <div className="relative mx-auto max-w-6xl px-5 py-20 sm:px-6 sm:py-28 lg:py-36">
          <div className="max-w-xl text-[#faf9f5]">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-white/25 bg-white/10 px-3.5 py-1 text-xs font-semibold tracking-wide text-white backdrop-blur-sm">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-300" />
              Personal Health Record Workspace
            </span>

            <h1 className="mt-5 font-display text-4xl font-bold leading-[1.1] tracking-tight text-white sm:text-5xl lg:text-[3.5rem]">
              Your health records, clearly organized.
            </h1>

            <p className="mt-5 text-base leading-relaxed text-white/85 sm:text-lg">
              Keep every lab report in one calm, private place. Read values alongside your
              original reference ranges, follow changes over time, and arrive at every
              appointment prepared.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-[#faf9f5] px-6 py-3 text-sm font-semibold text-[#0f5c4d] shadow-lg transition hover:bg-white"
              >
                Create Free Account
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/login"
                className="rounded-xl border border-white/40 bg-white/10 px-6 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/20"
              >
                Sign In
              </Link>
              {canInstall && (
                <button
                  onClick={promptInstall}
                  className="inline-flex items-center gap-2 rounded-xl border border-white/40 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/20"
                >
                  <Download className="h-4 w-4" />
                  Install App
                </button>
              )}
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-5 text-xs font-medium text-white/80">
              <span className="inline-flex items-center gap-1.5">
                <Lock className="h-3.5 w-3.5 text-emerald-300" /> Private per-account vault
              </span>
              <span className="inline-flex items-center gap-1.5">
                <FileText className="h-3.5 w-3.5 text-emerald-300" /> Printable visit summaries
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Languages className="h-3.5 w-3.5 text-emerald-300" /> English &amp; Hindi
              </span>
            </div>
          </div>
        </div>
      </section>

      <main className="mx-auto max-w-6xl px-5 py-16 sm:px-6 lg:py-20">
        {/* How It Works */}
        <section>
          <div className="max-w-xl">
            <p className="text-xs font-semibold uppercase tracking-widest text-[var(--accent)]">
              How it works
            </p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight">
              Quiet clarity for your medical paperwork
            </h2>
          </div>

          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {steps.map((s) => (
              <div
                key={s.num}
                className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-6 shadow-sm"
              >
                <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-[var(--accent-soft)] text-xs font-bold text-[var(--accent)]">
                  {s.num}
                </span>
                <h3 className="mt-4 text-base font-semibold">{s.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-[var(--muted)]">{s.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Core Features */}
        <section className="mt-20">
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {features.map(({ icon: Icon, title, desc }) => (
              <div
                key={title}
                className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-6 shadow-sm transition hover:-translate-y-0.5 hover:border-[var(--accent)]"
              >
                <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent)]">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-semibold">{title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-[var(--muted)]">{desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Call to action strip */}
        <section className="mt-20 rounded-3xl border border-[var(--border)] bg-[var(--surface)] p-8 text-center shadow-sm sm:p-12">
          <h2 className="font-display text-2xl font-bold tracking-tight sm:text-3xl">
            Install MediLens on your phone or desktop
          </h2>
          <p className="mx-auto mt-3 max-w-lg text-sm text-[var(--muted)] sm:text-base">
            Built as a fast, responsive web app — add it to your home screen for one-tap access
            to your organized health records whenever you visit the clinic.
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <Link
              to="/register"
              className="rounded-xl bg-[var(--accent)] px-6 py-2.5 text-sm font-semibold text-[var(--accent-fg)] transition hover:bg-[var(--accent-hover)]"
            >
              Get Started Free
            </Link>
            {canInstall && (
              <button
                onClick={promptInstall}
                className="inline-flex items-center gap-2 rounded-xl border border-[var(--border)] px-6 py-2.5 text-sm font-semibold text-[var(--ink)] transition hover:bg-[var(--surface-alt)]"
              >
                <Download className="h-4 w-4 text-[var(--accent)]" />
                Install App
              </button>
            )}
          </div>
        </section>
      </main>

      <footer className="border-t border-[var(--border)] bg-[var(--surface)]/70 py-8 text-center text-xs text-[var(--muted)]">
        <div className="mx-auto max-w-6xl px-5">
          <p className="font-medium text-[var(--ink)]">MediLens — Personal Health Record Workspace</p>
          <p className="mt-1">
            Informational only: MediLens does not diagnose diseases, prescribe medication, or recommend treatment changes.
          </p>
        </div>
      </footer>
    </div>
  );
};
