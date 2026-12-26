import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { Check, Edit3 } from "lucide-react";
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
    await api.post("/analysis/verify", {
      parameter_id: paramId,
      corrected_value: editVal,
      verification_status: "verified",
      reason: "User manual verification via MediLens UI",
    });
    setEditingId(null);
    load();
  };

  const badgeColor = (status: string) => {
    if (status === "Within Reference Range") return "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300";
    if (status === "Above Reference Range" || status === "Below Reference Range")
      return "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300";
    return "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300";
  };

  if (loading) return <div className="p-8 text-sm text-slate-500">Loading analysis...</div>;
  if (!data) return <div className="p-8 text-sm text-rose-500">Report analysis not found.</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Report Analysis &amp; Explainability</h1>
        <p className="text-sm text-slate-500">
          Category: <strong>{data.category}</strong> | Lab: {data.lab_name || "Unknown"} | Date:{" "}
          {data.report_date || "Not detected"}
        </p>
        <p className="mt-1 text-xs text-amber-700 dark:text-amber-400">{data.disclaimer}</p>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800/60">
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
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {(data.parameters as ParameterRow[]).map((p) => (
              <tr key={p.id}>
                <td className="px-4 py-3 font-medium">
                  {p.normalized_name}
                  {p.is_manually_corrected && (
                    <span className="ml-1.5 text-[10px] font-semibold text-cyan-600">(edited)</span>
                  )}
                </td>
                <td className="px-4 py-3">
                  {editingId === p.id ? (
                    <input
                      value={editVal}
                      onChange={(e) => setEditVal(e.target.value)}
                      className="w-20 rounded border px-2 py-1 text-xs dark:bg-slate-800"
                    />
                  ) : (
                    <>
                      {p.raw_value} <span className="text-slate-500">{p.normalized_unit}</span>
                    </>
                  )}
                </td>
                <td className="px-4 py-3 text-slate-500">{p.raw_reference_range || "Not printed"}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${badgeColor(p.validation_status)}`}>
                    {p.validation_status}
                  </span>
                </td>
                <td className="px-4 py-3 text-xs text-slate-500">
                  {p.extraction_confidence != null ? `${Math.round(p.extraction_confidence * 100)}%` : "N/A"}
                </td>
                <td className="px-4 py-3 text-xs text-slate-500 max-w-xs truncate" title={p.source_text || ""}>
                  p.{p.source_page}: {p.source_text}
                </td>
                <td className="px-4 py-3 text-right">
                  {editingId === p.id ? (
                    <button
                      onClick={() => saveCorrection(p.id)}
                      className="inline-flex items-center gap-1 rounded bg-teal-600 px-2.5 py-1 text-xs font-semibold text-white"
                    >
                      <Check className="h-3 w-3" /> Save
                    </button>
                  ) : (
                    <button
                      onClick={() => {
                        setEditingId(p.id);
                        setEditVal(p.raw_value || "");
                      }}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-teal-600 hover:underline"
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
  );
};
