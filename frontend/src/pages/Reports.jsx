import { useState } from "react";
import { generateReport, getReports, getPortfolios } from "../api/client";
import { useApi } from "../hooks/useApi";
import ReportList from "../components/ReportList";

export default function Reports() {
  const { data: reports, loading, refetch } = useApi(getReports);
  const { data: portfolios } = useApi(getPortfolios);
  const [generating, setGenerating] = useState(false);
  const [portfolioId, setPortfolioId] = useState("");
  const [error, setError] = useState(null);

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);
    try {
      await generateReport(portfolioId || null, false);
      refetch();
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-stone-800 dark:text-white">News Reports</h1>
      </div>

      <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
        <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-3">Generate New Report</h3>
        <div className="flex gap-3 items-end flex-wrap">
          <div>
            <label className="block text-xs text-stone-500 dark:text-slate-400 mb-1">Portfolio (optional)</label>
            <select
              value={portfolioId}
              onChange={(e) => setPortfolioId(e.target.value)}
              className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="">All Portfolios</option>
              {portfolios?.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light text-sm font-medium transition-colors disabled:opacity-50"
          >
            {generating ? "Generating..." : "Generate PDF Report"}
          </button>
        </div>
        {error && <p className="text-sm text-loss mt-2">{error}</p>}
      </div>

      <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
        <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-4">Report History</h3>
        {loading ? (
          <p className="text-stone-500 dark:text-slate-400">Loading...</p>
        ) : (
          <ReportList reports={reports} />
        )}
      </div>
    </div>
  );
}
