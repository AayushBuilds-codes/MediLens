import React from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Bot,
  FileCheck2,
  Languages,
  Lock,
  ShieldCheck,
  Sparkles,
  Stethoscope,
  Upload,
} from "lucide-react";
import heroImg from "../assets/medilens-hero.jpg";

const features = [
  {
    icon: Upload,
    title: "Private Document OCR",
    desc: "Upload PDF, JPG, or PNG lab reports with OpenCV preprocessing, bounding-box extraction, and SHA-256 duplicate protection.",
  },
  {
    icon: FileCheck2,
    title: "Explainable Extraction",
    desc: "Structured parameter extraction validated strictly against your original report's printed reference range — with inline manual corrections.",
  },
  {
    icon: Bot,
    title: "Grounded RAG Assistant",
    desc: "Ask questions in English or Hindi backed by Neon pgvector retrieval, strict user isolation, and page-level source citations.",
  },
  {
    icon: Activity,
    title: "Health Trends & Summaries",
    desc: "Track compatible historical measurements with Recharts and export informational Doctor Visit Summary PDFs.",
  },
];

const steps = [
  {
    num: "01",
    title: "Upload Your Report",
    desc: "Drag & drop lab PDFs or scans into your private, user-isolated storage vault.",
  },
  {
    num: "02",
    title: "OCR & Validate Parameters",
    desc: "Extract test values, units, and printed reference ranges with source-page evidence.",
  },
  {
    num: "03",
    title: "Ask, Trend & Prepare",
    desc: "Explore Recharts trends, query in English or Hindi, and export a doctor visit summary.",
  },
];

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      {/* Subtle top background glow */}
      <div className="pointer-events-none fixed inset-x-0 top-0 -z-10 h-[520px] bg-[radial-gradient(ellipse_at_top,_rgba(20,184,166,0.14),_transparent_65%)]" />

      {/* Navbar */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/80 backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/80">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-teal-500 to-cyan-600 text-white shadow-sm">
              <Stethoscope className="h-5 w-5" />
            </div>
            <span className="text-xl font-bold tracking-tight">MediLens</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="rounded-lg px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              Sign in
            </Link>
            <Link
              to="/register"
              className="inline-flex items-center gap-1.5 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-700"
            >
              Get Started
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-12 lg:py-20">
        {/* Split Hero Section */}
        <section className="grid items-center gap-12 lg:grid-cols-12">
          <div className="lg:col-span-6">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-teal-200/80 bg-teal-50 px-3.5 py-1 text-xs font-semibold text-teal-700 dark:border-teal-800 dark:bg-teal-950/70 dark:text-teal-300">
              <ShieldCheck className="h-3.5 w-3.5" />
              Informational Medical Document Intelligence
            </span>
            <h1 className="mt-5 text-4xl font-extrabold tracking-tight leading-tight sm:text-5xl">
              Understand Your Health Records,{" "}
              <span className="bg-gradient-to-r from-teal-600 to-cyan-500 bg-clip-text text-transparent">
                Intelligently.
              </span>
            </h1>
            <p className="mt-5 text-base text-slate-600 leading-relaxed sm:text-lg dark:text-slate-400">
              MediLens transforms medical PDFs and lab reports into structured, explainable data,
              historical trends, and grounded English/Hindi Q&amp;A powered by Neon Serverless PostgreSQL
              and pgvector.
            </p>

            <div className="mt-8 flex flex-wrap gap-3.5">
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-teal-600 px-6 py-3 text-sm font-semibold text-white shadow-md shadow-teal-600/20 transition hover:bg-teal-700"
              >
                Create Free Account
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/login"
                className="rounded-xl border border-slate-300 bg-white px-6 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                Open Dashboard
              </Link>
            </div>

            {/* Trust pills */}
            <div className="mt-7 flex flex-wrap items-center gap-4 text-xs font-medium text-slate-500 dark:text-slate-400">
              <span className="inline-flex items-center gap-1.5">
                <Lock className="h-3.5 w-3.5 text-teal-600" /> Per-User Isolation
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Sparkles className="h-3.5 w-3.5 text-cyan-600" /> Source-Cited RAG
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Languages className="h-3.5 w-3.5 text-teal-600" /> English &amp; Hindi
              </span>
            </div>

            <p className="mt-5 text-xs text-slate-500">
              Disclaimer: MediLens is strictly informational and does not diagnose diseases, prescribe medication, or recommend treatment changes.
            </p>
          </div>

          {/* Custom AI Hero Illustration */}
          <div className="relative lg:col-span-6">
            <div className="absolute -inset-3 rounded-3xl bg-gradient-to-tr from-teal-400/20 via-cyan-300/15 to-transparent blur-2xl" />
            <div className="relative overflow-hidden rounded-3xl border border-slate-200/80 bg-white shadow-xl shadow-slate-200/60 dark:border-slate-800 dark:bg-slate-900 dark:shadow-black/40">
              <img
                src={heroImg}
                alt="MediLens glass lens inspecting glowing medical lab charts and privacy shield"
                className="h-auto w-full object-cover"
              />
            </div>

            {/* Subtle floating badges */}
            <div className="absolute -bottom-4 left-4 hidden items-center gap-2 rounded-xl border border-slate-200 bg-white/95 px-3.5 py-2 text-xs font-semibold text-slate-800 shadow-lg backdrop-blur sm:flex dark:border-slate-700 dark:bg-slate-900/95 dark:text-slate-100">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              Neon pgvector Powered
            </div>
            <div className="absolute -top-3 right-4 hidden items-center gap-2 rounded-xl border border-slate-200 bg-white/95 px-3.5 py-2 text-xs font-semibold text-slate-800 shadow-lg backdrop-blur sm:flex dark:border-slate-700 dark:bg-slate-900/95 dark:text-slate-100">
              <ShieldCheck className="h-3.5 w-3.5 text-teal-600" />
              Reference-Range Validated
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section className="mt-24">
          <div className="text-center">
            <p className="text-xs font-semibold uppercase tracking-wider text-teal-600 dark:text-teal-400">
              How It Works
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
              From raw lab PDFs to clear answers
            </h2>
          </div>
          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {steps.map((s) => (
              <div
                key={s.num}
                className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900"
              >
                <span className="text-xs font-bold tracking-widest text-teal-600 dark:text-teal-400">
                  STEP {s.num}
                </span>
                <h3 className="mt-2 text-base font-semibold">{s.title}</h3>
                <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">{s.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Core Features */}
        <section className="mt-20 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, desc }) => (
            <div
              key={title}
              className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-0.5 hover:border-teal-300 hover:shadow-md dark:border-slate-800 dark:bg-slate-900 dark:hover:border-teal-700"
            >
              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-teal-50 text-teal-600 dark:bg-teal-950 dark:text-teal-400">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="text-base font-semibold">{title}</h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{desc}</p>
            </div>
          ))}
        </section>
      </main>

      <footer className="mt-12 border-t border-slate-200/80 bg-white/60 py-6 text-center text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900/40">
        MediLens — Understand Your Health Records, Intelligently. Informational use only; not a diagnostic or medical device.
      </footer>
    </div>
  );
};
