import React, { useEffect, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../services/api";

export const TrendsPage: React.FC = () => {
  const [seriesMap, setSeriesMap] = useState<Record<string, any[]>>({});
  const [selected, setSelected] = useState<string>("");

  useEffect(() => {
    api.get("/history/trends").then(({ data }) => {
      const s = data.series || {};
      setSeriesMap(s);
      const keys = Object.keys(s);
      if (keys.length > 0) setSelected(keys[0]);
    });
  }, []);

  const keys = Object.keys(seriesMap);
  const points = selected ? seriesMap[selected] || [] : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Health Trends Dashboard</h1>
        <p className="text-sm text-slate-500">
          Series are grouped strictly by matching parameter name and unit to avoid misleading comparisons.
        </p>
      </div>

      {keys.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
          Upload and analyze at least one report to visualize parameter trends.
        </div>
      ) : (
        <>
          <div className="flex flex-wrap gap-2">
            {keys.map((k) => (
              <button
                key={k}
                onClick={() => setSelected(k)}
                className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                  selected === k
                    ? "bg-teal-600 text-white"
                    : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
                }`}
              >
                {k}
              </button>
            ))}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="mb-4 text-base font-semibold">{selected}</h2>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={points}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#94a3b833" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip
                    formatter={(val: any, _name: any, item: any) => [
                      `${val} ${item.payload.unit || ""} (Ref: ${item.payload.reference_range || "N/A"})`,
                      selected,
                    ]}
                  />
                  <Line type="monotone" dataKey="value" stroke="#0d9488" strokeWidth={2.5} dot={{ r: 5 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
