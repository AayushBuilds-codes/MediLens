import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowUpRight,
  BookOpenCheck,
  CheckCircle2,
  FileText,
  Search,
  Trash2,
  Upload,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

interface DocItem {
  id: string;
  original_filename: string;
  category: string;
  processing_status: string;
  report_date: string | null;
  page_count: number;
  created_at: string;
}

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [docs, setDocs] = useState<DocItem[]>([]);
  const [historyCount, setHistoryCount] = useState(0);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [dRes, hRes] = await Promise.all([
        api.get("/documents?page_size=50"),
        api.get("/history?limit=100"),
      ]);
      setDocs(dRes.data.items || []);
      setHistoryCount((hRes.data || []).length);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDelete = async (id: string) => {
    if (!confirm("Permanently delete this report and its extracted data?")) return;
    await api.delete(`/documents/${id}`);
    loadData();
  };

  const filteredDocs = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return docs;
    return docs.filter(
      (d) =>
        d.original_filename.toLowerCase().includes(q) ||
        d.category.toLowerCase().includes(q) ||
        d.processing_status.toLowerCase().includes(q)
    );
  }, [docs, query]);

  const analyzedCount = docs.filter((d) => d.processing_status === "analyzed").length;
  const firstName = user?.full_name?.split(" ")[0] || "there";
  const todayLabel = new Date().toLocaleDateString(undefined, {
    weekday: "long",
    month: "long",
    day: "numeric",
  });

  const statusBadge = (status: string) => {
    if (status === "analyzed" || status === "ocr_completed") {
      return "bg-[var(--accent-soft)] text-[var(--accent)]";
    }
    if (status === "failed") {
      return "bg-rose-500/12 text-rose-600 dark:text-rose-400";
    }
    return "bg-[var(--surface-alt)] text-[var(--muted)]";
  };

  return (
    <div className="space-y-6">
      {/* Greeting & Quick CTA */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-[var(--muted)]">
            {todayLabel}
          </p>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight sm:text-3xl">
            Welcome back, {firstName}
          </h1>
          <p className="mt-1 text-sm text-[var(--muted)]">
            Here is a calm summary of your uploaded reports and recorded values.
          </p>
        </div>

        <Link
          to="/upload"
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-[var(--accent)] px-4 py-2.5 text-sm font-semibold text-[var(--accent-fg)] shadow-sm transition hover:bg-[var(--accent-hover)]"
        >
          <Upload className="h-4 w-4" />
          Upload Report
        </Link>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--muted)]">
              Total Reports
            </span>
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent)]">
              <FileText className="h-4 w-4" />
            </span>
          </div>
          <p className="mt-3 font-display text-3xl font-bold">{docs.length}</p>
          <p className="mt-1 text-xs text-[var(--muted)]">Stored privately in your vault</p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--muted)]">
              Reviewed &amp; Ready
            </span>
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent)]">
              <CheckCircle2 className="h-4 w-4" />
            </span>
          </div>
          <p className="mt-3 font-display text-3xl font-bold">{analyzedCount}</p>
          <p className="mt-1 text-xs text-[var(--muted)]">With reference ranges checked</p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--muted)]">
              Recorded Values
            </span>
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent)]">
              <Activity className="h-4 w-4" />
            </span>
          </div>
          <p className="mt-3 font-display text-3xl font-bold">{historyCount}</p>
          <p className="mt-1 text-xs text-[var(--muted)]">Available for timeline &amp; trends</p>
        </div>
      </div>

      {/* Quick Actions Strip */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Link
          to="/upload"
          className="flex items-center justify-between rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm font-medium transition hover:border-[var(--accent)]"
        >
          <span className="flex items-center gap-2">
            <Upload className="h-4 w-4 text-[var(--accent)]" />
            Add report
          </span>
          <ArrowUpRight className="h-4 w-4 text-[var(--muted)]" />
        </Link>
        <Link
          to="/trends"
          className="flex items-center justify-between rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm font-medium transition hover:border-[var(--accent)]"
        >
          <span className="flex items-center gap-2">
            <Activity className="h-4 w-4 text-[var(--accent)]" />
            View trends
          </span>
          <ArrowUpRight className="h-4 w-4 text-[var(--muted)]" />
        </Link>
        <Link
          to="/assistant"
          className="flex items-center justify-between rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm font-medium transition hover:border-[var(--accent)]"
        >
          <span className="flex items-center gap-2">
            <BookOpenCheck className="h-4 w-4 text-[var(--accent)]" />
            Record guide
          </span>
          <ArrowUpRight className="h-4 w-4 text-[var(--muted)]" />
        </Link>
        <Link
          to="/summary"
          className="flex items-center justify-between rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm font-medium transition hover:border-[var(--accent)]"
        >
          <span className="flex items-center gap-2">
            <FileText className="h-4 w-4 text-[var(--accent)]" />
            Visit summary
          </span>
          <ArrowUpRight className="h-4 w-4 text-[var(--muted)]" />
        </Link>
      </div>

      {/* Recent Reports */}
      <div className="overflow-hidden rounded-2xl border border-[var(--border)] bg-[var(--surface)] shadow-sm">
        <div className="flex flex-col gap-3 border-b border-[var(--border)] px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
          <h2 className="font-display text-lg font-bold">Recent Reports</h2>
          <div className="relative w-full sm:w-64">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted)]" />
            <input
              type="search"
              placeholder="Search filename or category..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] py-1.5 pl-9 pr-3 text-sm text-[var(--ink)] placeholder:text-[var(--muted)] focus:border-[var(--accent)] focus:outline-none"
            />
          </div>
        </div>

        {loading ? (
          <div className="space-y-3 p-5">
            {[1, 2, 3].map((n) => (
              <div key={n} className="h-12 animate-pulse rounded-xl bg-[var(--surface-alt)]" />
            ))}
          </div>
        ) : filteredDocs.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-[var(--accent-soft)] text-[var(--accent)]">
              <FileText className="h-6 w-6" />
            </div>
            <p className="text-sm font-medium">
              {query ? "No matching reports found." : "Your report vault is empty."}
            </p>
            <p className="mt-1 text-xs text-[var(--muted)]">
              {query
                ? "Try clearing your search filter."
                : "Upload your first PDF or image report to get started."}
            </p>
            {!query && (
              <Link
                to="/upload"
                className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-[var(--accent)] px-4 py-2 text-xs font-semibold text-[var(--accent-fg)]"
              >
                <Upload className="h-3.5 w-3.5" />
                Upload Report
              </Link>
            )}
          </div>
        ) : (
          <>
            {/* Mobile Card List */}
            <div className="divide-y divide-[var(--border)] md:hidden">
              {filteredDocs.map((doc) => (
                <div key={doc.id} className="space-y-2.5 p-4">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold">{doc.original_filename}</p>
                      <p className="text-xs text-[var(--muted)]">
                        {doc.category} · {doc.report_date || doc.created_at.slice(0, 10)}
                      </p>
                    </div>
                    <span
                      className={`shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${statusBadge(
                        doc.processing_status
                      )}`}
                    >
                      {doc.processing_status.replace(/_/g, " ")}
                    </span>
                  </div>
                  <div className="flex items-center justify-between pt-1">
                    <Link
                      to={`/analysis/${doc.id}`}
                      className="text-xs font-semibold text-[var(--accent)] hover:underline"
                    >
                      Open report →
                    </Link>
                    <button
                      onClick={() => handleDelete(doc.id)}
                      className="inline-flex items-center gap-1 text-xs text-rose-500 hover:text-rose-700"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* Desktop Table */}
            <div className="hidden overflow-x-auto md:block">
              <table className="w-full text-left text-sm">
                <thead className="bg-[var(--surface-alt)] text-xs font-semibold uppercase tracking-wider text-[var(--muted)]">
                  <tr>
                    <th className="px-5 py-3">Document</th>
                    <th className="px-5 py-3">Category</th>
                    <th className="px-5 py-3">Date</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border)]">
                  {filteredDocs.map((doc) => (
                    <tr key={doc.id} className="transition hover:bg-[var(--surface-alt)]/50">
                      <td className="px-5 py-3.5 font-medium">{doc.original_filename}</td>
                      <td className="px-5 py-3.5 text-[var(--muted)]">{doc.category}</td>
                      <td className="px-5 py-3.5 text-[var(--muted)]">
                        {doc.report_date || doc.created_at.slice(0, 10)}
                      </td>
                      <td className="px-5 py-3.5">
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${statusBadge(
                            doc.processing_status
                          )}`}
                        >
                          {doc.processing_status.replace(/_/g, " ")}
                        </span>
                      </td>
                      <td className="space-x-4 px-5 py-3.5 text-right">
                        <Link
                          to={`/analysis/${doc.id}`}
                          className="text-xs font-semibold text-[var(--accent)] hover:underline"
                        >
                          Open Report
                        </Link>
                        <button
                          onClick={() => handleDelete(doc.id)}
                          className="inline-flex items-center text-rose-500 transition hover:text-rose-700"
                          title="Delete document"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
};
