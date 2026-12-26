import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Activity, Bot, FileText, Trash2, Upload } from "lucide-react";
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
  const [docs, setDocs] = useState<DocItem[]>([]);
  const [historyCount, setHistoryCount] = useState(0);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [dRes, hRes] = await Promise.all([api.get("/documents?page_size=20"), api.get("/history?limit=100")]);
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

  const analyzedCount = docs.filter((d) => d.processing_status === "analyzed").length;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-sm text-slate-500">Overview of your uploaded medical reports and extracted values.</p>
        </div>
        <Link
          to="/upload"
          className="inline-flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700"
        >
          <Upload className="h-4 w-4" />
          Upload Report
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Total Reports</span>
            <FileText className="h-4 w-4 text-teal-600" />
          </div>
          <p className="mt-2 text-3xl font-bold">{docs.length}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Analyzed Reports</span>
            <Activity className="h-4 w-4 text-cyan-600" />
          </div>
          <p className="mt-2 text-3xl font-bold">{analyzedCount}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Extracted Parameters</span>
            <Bot className="h-4 w-4 text-indigo-600" />
          </div>
          <p className="mt-2 text-3xl font-bold">{historyCount}</p>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b border-slate-200 px-5 py-4 dark:border-slate-800">
          <h2 className="text-base font-semibold">Recent Reports</h2>
        </div>
        {loading ? (
          <div className="p-8 text-center text-sm text-slate-500">Loading reports...</div>
        ) : docs.length === 0 ? (
          <div className="p-8 text-center">
            <p className="text-sm text-slate-500">No reports uploaded yet.</p>
            <Link to="/upload" className="mt-2 inline-block text-sm font-semibold text-teal-600 hover:underline">
              Upload your first synthetic lab report
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800/60">
                <tr>
                  <th className="px-5 py-3">File</th>
                  <th className="px-5 py-3">Category</th>
                  <th className="px-5 py-3">Date</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {docs.map((doc) => (
                  <tr key={doc.id} className="hover:bg-slate-50/60 dark:hover:bg-slate-800/40">
                    <td className="px-5 py-3 font-medium">{doc.original_filename}</td>
                    <td className="px-5 py-3">{doc.category}</td>
                    <td className="px-5 py-3 text-slate-500">{doc.report_date || doc.created_at.slice(0, 10)}</td>
                    <td className="px-5 py-3">
                      <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-medium text-teal-700 dark:bg-teal-950 dark:text-teal-300">
                        {doc.processing_status}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-right space-x-3">
                      <Link
                        to={`/analysis/${doc.id}`}
                        className="text-xs font-semibold text-teal-600 hover:underline"
                      >
                        View Analysis
                      </Link>
                      <button
                        onClick={() => handleDelete(doc.id)}
                        className="inline-flex items-center text-rose-500 hover:text-rose-700"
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
        )}
      </div>
    </div>
  );
};
