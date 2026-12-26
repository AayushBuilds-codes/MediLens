import React, { useEffect, useState } from "react";
import { api } from "../services/api";

export const HistoryPage: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");

  const load = async () => {
    const params = new URLSearchParams();
    if (search.trim()) params.set("search", search.trim());
    if (category) params.set("category", category);
    const { data } = await api.get(`/history?${params.toString()}`);
    setItems(data || []);
  };

  useEffect(() => {
    load();
  }, [category]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Medical History</h1>
        <p className="text-sm text-slate-500">Chronological extracted parameter records across your reports.</p>
      </div>

      <div className="flex flex-wrap gap-3">
        <input
          placeholder="Search parameter (e.g., Hemoglobin)..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && load()}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        />
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        >
          <option value="">All Categories</option>
          <option value="CBC">CBC</option>
          <option value="Lipid Profile">Lipid Profile</option>
          <option value="Blood Glucose">Blood Glucose</option>
          <option value="Thyroid Profile">Thyroid Profile</option>
          <option value="Liver Function Test">Liver Function Test</option>
          <option value="Kidney Function Test">Kidney Function Test</option>
          <option value="Vitamin Profile">Vitamin Profile</option>
        </select>
        <button onClick={load} className="rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white">
          Filter
        </button>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800/60">
            <tr>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3">Parameter</th>
              <th className="px-4 py-3">Value</th>
              <th className="px-4 py-3">Ref. Range</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {items.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                  No historical records match your filter.
                </td>
              </tr>
            ) : (
              items.map((item) => (
                <tr key={item.id}>
                  <td className="px-4 py-3 text-slate-500">{item.recorded_date || "N/A"}</td>
                  <td className="px-4 py-3 font-medium">{item.parameter_name}</td>
                  <td className="px-4 py-3">
                    {item.raw_value} <span className="text-slate-500">{item.unit}</span>
                  </td>
                  <td className="px-4 py-3 text-slate-500">{item.reference_range || "Not printed"}</td>
                  <td className="px-4 py-3">{item.category}</td>
                  <td className="px-4 py-3 text-xs font-medium">{item.validation_status}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
