import React from "react";
import { Link } from "react-router-dom";
import { Activity, Bot, FileCheck2, ShieldCheck, Stethoscope, Upload } from "lucide-react";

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

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <header className="border-b border-slate-200/80 bg-white/80 backdrop-blur dark:border-slate-800 dark:bg-slate-900/80">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white">
              <Stethoscope className="h-5 w-5" />
            </div>
            <span className="text-xl font-bold tracking-tight">MediLens</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="rounded-lg px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              Sign in
            </Link>
            <Link
              to="/register"
              className="rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-teal-700"
            >
              Get Started
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-16 lg:py-24">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-700 dark:bg-teal-950 dark:text-teal-300">
            <ShieldCheck className="h-3.5 w-3.5" />
            Informational Medical Document Intelligence
          </span>
          <h1 className="mt-6 text-4xl font-extrabold tracking-tight sm:text-5xl">
            Understand Your Health Records,{" "}
            <span className="text-teal-600 dark:text-teal-400">Intelligently.</span>
          </h1>
          <p className="mt-5 text-lg text-slate-600 dark:text-slate-400">
            MediLens transforms medical PDFs and lab reports into structured, explainable data,
            historical trends, and grounded English/Hindi Q&amp;A powered by Neon Serverless PostgreSQL
            and pgvector.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-4">
            <Link
              to="/register"
              className="rounded-xl bg-teal-600 px-6 py-3 text-sm font-semibold text-white shadow-md hover:bg-teal-700"
            >
              Create Free Account
            </Link>
            <Link
              to="/login"
              className="rounded-xl border border-slate-300 bg-white px-6 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            >
              Open Dashboard
            </Link>
          </div>
          <p className="mt-5 text-xs text-slate-500">
            Disclaimer: MediLens is strictly informational and does not diagnose diseases, prescribe medication, or recommend treatment changes.
          </p>
        </div>

        <section className="mt-20 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, desc }) => (
            <div
              key={title}
              className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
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
    </div>
  );
};
