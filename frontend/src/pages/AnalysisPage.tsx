import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Activity, ArrowLeft, Check, Edit3, FileText } from "lucide-react";
import { api } from "../services/api";

interface ParameterRow {
  id: string;
  raw_test_name: string;
  normalized_name: string;
  raw_value: string | null;
  normalized_unit: string | null;
  raw_reference_range: string | null;
  validation_status: string;
  extraction_confidence: number | null;
  verification_status: string;
  is_manually_corrected: boolean;
  source_page: number | null;
  source_text: string | null;
}

export const AnalysisPage: React.FC = () => {
  const { documentId } = useParams();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editVal, setEditVal] = useState("");
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get(`/analysis/${documentId}`);
      setData(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (documentId) load();
  }, [documentId]);

  const saveCorrection = async (paramId: string) => {
    setSaving(true);
    try {
      await api.post("/analysis/verify", {
        parameter_id: paramId,
        corrected_value: editVal,
        verification_status: "verified",
        reason: "User manual verification via MediLens UI",
      });
      setEditingId(null);
      await load();
    } finally {
      setSaving(false);
    }
  };

  const badgeColor = (status: string) => {
    if (status === "Within Reference Range") {
      return "bg-[var(--accent-soft)] text-[var(--accent)]";
    }
    if (status === "Above Reference Range" || status === "Below Reference Range") {
      return "bg-amber-500/15 text-amber-700 dark:text-amber-300";
    }
    return "bg-[var(--surface-alt)] text-[var(--muted)]";
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-10 w-64 animate-pulse rounded-xl bg-[var(--surface-alt)]" />
        <div className="h-64 animate-pulse rounded-2xl bg-[var(--surface-alt)]" />
      </div>
    );
  }
  if (!data) {
    return (
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-8 text-center">
        <p className="text-sm font-medium text-rose-500">Report analysis not found.</p>
        <Link to="/dashboard" className="mt-3 inline-block text-sm font-semibold text-[var(--accent)] hover:underline">
          ← Back to Overview
        </Link>
      </div>
    );
  }

  const params: ParameterRow[] = data.parameters || [];
  const withinCount = params.filter((p) => p.validation_status === "Within Reference Range").length;
  const outsideCount = params.filter(
    (p) => p.validation_status === "Above Reference Range" || p.validation_status === "Below Reference Range"
  ).length;
  const editedCount = params.filter((p) => p.is_manually_corrected).length;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--muted)] hover:text-[var(--accent)]"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to Overview
          </Link>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight sm:text-3xl">
            Report Analysis
          </h1>
          <p className="mt-0.5 text-sm text-[var(--muted)]">
            <strong className="text-[var(--ink)]">{data.category}</strong> · {data.lab_name || "Unknown lab"} ·{" "}
            {data.report_date || "Date not detected"}
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link
            to="/trends"
            className="inline-flex items-center gap-1.5 rounded-xl border border-[var(--border)] bg-[var(--surface)] px-3.5 py-2 text-xs font-semibold hover:border-[var(--accent)]"
          >
            <Activity className="h-3.5 w-3.5 text-[var(--accent)]" />
            View Trends
          </Link>
          <Link
            to="/summary"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[var(--accent)] px-3.5 py-2 text-xs font-semibold text-[var(--accent-fg)] hover:bg-[var(--accent-hover)]"
          >
            <FileText className="h-3.5 w-3.5" />
            Visit Summary
          </Link>
        </div>
      </div>

      {/* Summary Pills */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-[var(--muted)]">Parameters</p>
          <p className="mt-1 font-display text-2xl font-bold">{params.length}</p>
        </div>
        <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-[var(--muted)]">Within Range</p>
          <p className="mt-1 font-display text-2xl font-bold text-[var(--accent)]">{withinCount}</p>
        </div>
        <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-[var(--muted)]">Outside Range</p>
          <p className="mt-1 font-display text-2xl font-bold text-amber-600 dark:text-amber-400">{outsideCount}</p>
        </div>
        <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-[var(--muted)]">Verified / Edited</p>
          <p className="mt-1 font-display text-2xl font-bold">{editedCount}</p>
        </div>
      </div>

      <p className="rounded-xl border border-[var(--border)] bg-[var(--surface-alt)] px-4 py-2.5 text-xs text-[var(--muted)]">
        {data.disclaimer}
      </p>

      {params.length === 0 ? (
        <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-10 text-center text-sm text-[var(--muted)]">
          No structured parameters were extracted from this document yet.
        </div>
      ) : (
        <div className="overflow-hidden rounded-2xl border border-[var(--border)] bg-[var(--surface)] shadow-sm">
          {/* Mobile Card View */}
          <div className="divide-y divide-[var(--border)] md:hidden">
            {params.map((p) => (
              <div key={p.id} className="space-y-2 p-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-sm font-semibold">
                      {p.normalized_name}
                      {p.is_manually_corrected && (
                        <span className="ml-1.5 text-[10px] font-semibold text-[var(--accent)]">(edited)</span>
                      )}
                    </p>
                    <p className="text-xs text-[var(--muted)]">
                      Ref: {p.raw_reference_range || "Not printed"}
                    </p>
                  </div>
                  <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-[10px] font-semibold ${badgeColor(p.validation_status)}`}>
                    {p.validation_status.replace(" Reference Range", "")}
                  </span>
                </div>

                <div className="flex items-center justify-between pt-1">
                  {editingId === p.id ? (
                    <div className="flex items-center gap-2">
                      <input
                        value={editVal}
                        onChange={(e) => setEditVal(e.target.value)}
                        className="w-24 rounded-lg border border-[var(--border)] bg-[var(--bg)] px-2.5 py-1 text-sm focus:border-[var(--accent)] focus:outline-none"
                      />
                      <button
                        disabled={saving}
                        onClick={() => saveCorrection(p.id)}
                        className="inline-flex items-center gap-1 rounded-lg bg-[var(--accent)] px-3 py-1 text-xs font-semibold text-[var(--accent-fg)]"
                      >
                        <Check className="h-3 w-3" /> Save
                      </button>
                    </div>
                  ) : (
                    <p className="text-base font-bold">
                      {p.raw_value}{" "}
                      <span className="text-xs font-normal text-[var(--muted)]">{p.normalized_unit}</span>
                    </p>
                  )}

                  {editingId !== p.id && (
                    <button
                      onClick={() => {
                        setEditingId(p.id);
                        setEditVal(p.raw_value || "");
                      }}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--accent)]"
                    >
                      <Edit3 className="h-3.5 w-3.5" /> Edit
                    </button>
                  )}
                </div>

                <p className="truncate text-[11px] text-[var(--muted)]" title={p.source_text || ""}>
                  Source p.{p.source_page}: {p.source_text}
                </p>
              </div>
            ))}
          </div>

          {/* Desktop Table View */}
          <div className="hidden overflow-x-auto md:block">
            <table className="w-full text-left text-sm">
              <thead className="bg-[var(--surface-alt)] text-xs font-semibold uppercase tracking-wider text-[var(--muted)]">
                <tr>
                  <th className="px-4 py-3">Parameter</th>
                  <th className="px-4 py-3">Value</th>
                  <th className="px-4 py-3">Printed Ref. Range</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Confidence</th>
                  <th className="px-4 py-3">Source Evidence</th>
                  <th className="px-4 py-3 text-right">Verify</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)]">
                {params.map((p) => (
                  <tr key={p.id} className="transition hover:bg-[var(--surface-alt)]/50">
                    <td className="px-4 py-3.5 font-medium">
                      {p.normalized_name}
                      {p.is_manually_corrected && (
                        <span className="ml-1.5 text-[10px] font-semibold text-[var(--accent)]">(edited)</span>
                      )}
                    </td>
                    <td className="px-4 py-3.5">
                      {editingId === p.id ? (
                        <input
                          value={editVal}
                          onChange={(e) => setEditVal(e.target.value)}
                          className="w-24 rounded-lg border border-[var(--border)] bg-[var(--bg)] px-2 py-1 text-xs focus:border-[var(--accent)] focus:outline-none"
                        />
                      ) : (
                        <>
                          <strong>{p.raw_value}</strong>{" "}
                          <span className="text-[var(--muted)]">{p.normalized_unit}</span>
                        </>
                      )}
                    </td>
                    <td className="px-4 py-3.5 text-[var(--muted)]">{p.raw_reference_range || "Not printed"}</td>
                    <td className="px-4 py-3.5">
                      <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${badgeColor(p.validation_status)}`}>
                        {p.validation_status}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-xs text-[var(--muted)]">
                      {p.extraction_confidence != null ? `${Math.round(p.extraction_confidence * 100)}%` : "N/A"}
                    </td>
                    <td className="max-w-xs truncate px-4 py-3.5 text-xs text-[var(--muted)]" title={p.source_text || ""}>
                      p.{p.source_page}: {p.source_text}
                    </td>
                    <td className="px-4 py-3.5 text-right">
                      {editingId === p.id ? (
                        <button
                          disabled={saving}
                          onClick={() => saveCorrection(p.id)}
                          className="inline-flex items-center gap-1 rounded-lg bg-[var(--accent)] px-2.5 py-1 text-xs font-semibold text-[var(--accent-fg)]"
                        >
                          <Check className="h-3 w-3" /> Save
                        </button>
                      ) : (
                        <button
                          onClick={() => {
                            setEditingId(p.id);
                            setEditVal(p.raw_value || "");
                          }}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--accent)] hover:underline"
                        >
                          <Edit3 className="h-3.5 w-3.5" /> Edit
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
