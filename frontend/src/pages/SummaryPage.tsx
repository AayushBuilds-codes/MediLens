import React, { useEffect, useState } from "react";
import { Download, FilePlus2 } from "lucide-react";
import { api } from "../services/api";

export const SummaryPage: React.FC = () => {
  const [docs, setDocs] = useState<any[]>([]);
  const [summaries, setSummaries] = useState<any[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [title, setTitle] = useState("Doctor Visit Summary");
  const [busy, setBusy] = useState(false);

  const load = async () => {
    const [dRes, sRes] = await Promise.all([api.get("/documents?page_size=50"), api.get("/summary")]);
    setDocs(dRes.data.items || []);
    setSummaries(sRes.data || []);
  };

  useEffect(() => {
    load();
  }, []);

  const toggleDoc = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const generate = async () => {
    if (selectedIds.length === 0) return;
    setBusy(true);
    try {
      await api.post("/summary/generate", { title, document_ids: selectedIds, language: "en" });
      await load();
    } finally {
      setBusy(false);
    }
  };

  const downloadPdf = async (id: string) => {
    const res = await api.get(`/summary/${id}/download`, { responseType: "blob" });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = `medilens_summary_${id}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold tracking-tight">Doctor Visit Summary</h1>
        <p className="text-sm text-[var(--muted)]">
          Generate a clean, printable informational summary for your next appointment (not a diagnosis).
        </p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-4 dark:border-slate-800 dark:bg-slate-900">
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="w-full max-w-md rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm dark:border-slate-700"
        />
        <div className="space-y-2">
          {docs.map((d) => (
            <label key={d.id} className="flex items-center gap-2.5 text-sm">
              <input
                type="checkbox"
                checked={selectedIds.includes(d.id)}
                onChange={() => toggleDoc(d.id)}
                className="rounded border-slate-300 text-teal-600"
              />
              <span>
                {d.original_filename} <span className="text-xs text-slate-500">({d.category})</span>
              </span>
            </label>
          ))}
        </div>
        <button
          onClick={generate}
          disabled={selectedIds.length === 0 || busy}
          className="inline-flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-50"
        >
          <FilePlus2 className="h-4 w-4" />
          {busy ? "Generating..." : "Generate PDF Summary"}
        </button>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b border-slate-200 px-5 py-3 text-sm font-semibold dark:border-slate-800">
          Generated Summaries
        </div>
        <div className="divide-y divide-slate-100 dark:divide-slate-800">
          {summaries.length === 0 ? (
            <div className="p-6 text-sm text-slate-500">No summaries generated yet.</div>
          ) : (
            summaries.map((s) => (
              <div key={s.id} className="flex items-center justify-between px-5 py-3 text-sm">
                <div>
                  <p className="font-medium">{s.title}</p>
                  <p className="text-xs text-slate-500">
                    {s.document_count} report(s) · {s.unverified_count} unverified item(s)
                  </p>
                </div>
                <button
                  onClick={() => downloadPdf(s.id)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-teal-600 px-3 py-1.5 text-xs font-semibold text-teal-600 hover:bg-teal-50"
                >
                  <Download className="h-3.5 w-3.5" /> PDF
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
