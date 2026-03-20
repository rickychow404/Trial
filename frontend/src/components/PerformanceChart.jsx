import { useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from "recharts";
import { getPerformance } from "../api/client";
import { useApi } from "../hooks/useApi";

const PERIODS = ["1mo", "3mo", "6mo", "1y", "5y"];

export default function PerformanceChart({ portfolioId }) {
  const [period, setPeriod] = useState("1y");
  const { data: perf, loading } = useApi(() => getPerformance(portfolioId, period), [portfolioId, period]);

  return (
    <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300">Performance vs S&P 500</h3>
        <div className="flex gap-1">
          {PERIODS.map((p) => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={`px-2 py-1 text-xs rounded font-medium transition-colors ${
                period === p
                  ? "bg-primary text-white"
                  : "text-stone-500 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-700"
              }`}
            >
              {p.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="h-64 flex items-center justify-center text-stone-500 dark:text-slate-400">Loading...</div>
      ) : perf?.series?.length ? (
        <>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={perf.series}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} tickFormatter={(d) => d.slice(5)} stroke="#9CA3AF" />
              <YAxis tick={{ fontSize: 10 }} stroke="#9CA3AF" />
              <Tooltip contentStyle={{ fontSize: "12px", borderRadius: "8px" }} />
              <Legend />
              <Line type="monotone" dataKey="portfolio_value" name="Portfolio" stroke="#2563EB" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="benchmark_value" name="S&P 500" stroke="#D97706" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
          <div className="flex gap-6 mt-3 text-sm">
            <span className="text-stone-600 dark:text-slate-400">
              Portfolio: <span className={perf.portfolio_return_pct >= 0 ? "text-gain font-medium" : "text-loss font-medium"}>{perf.portfolio_return_pct.toFixed(2)}%</span>
            </span>
            <span className="text-stone-600 dark:text-slate-400">
              S&P 500: <span className={perf.benchmark_return_pct >= 0 ? "text-gain font-medium" : "text-loss font-medium"}>{perf.benchmark_return_pct.toFixed(2)}%</span>
            </span>
          </div>
        </>
      ) : (
        <div className="h-64 flex items-center justify-center text-stone-500 dark:text-slate-400">No performance data available</div>
      )}
    </div>
  );
}
