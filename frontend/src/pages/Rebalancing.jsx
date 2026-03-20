import { useState } from "react";
import { useParams } from "react-router-dom";
import { getTargetRebalance, getMPTRebalance, getHoldings } from "../api/client";
import { useApi } from "../hooks/useApi";
import RebalancePanel from "../components/RebalancePanel";

export default function Rebalancing() {
  const { id } = useParams();
  const { data: holdings } = useApi(() => getHoldings(id), [id]);
  const [tab, setTab] = useState("target");
  const [targets, setTargets] = useState({});
  const [riskTolerance, setRiskTolerance] = useState("medium");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Initialize targets when holdings load
  if (holdings?.length && Object.keys(targets).length === 0) {
    const even = Math.floor(100 / holdings.length);
    const init = {};
    holdings.forEach((h, i) => {
      init[h.ticker] = i === 0 ? 100 - even * (holdings.length - 1) : even;
    });
    setTargets(init);
  }

  const runTarget = async () => {
    setLoading(true);
    setError(null);
    try {
      const str = Object.entries(targets).map(([t, p]) => `${t}:${p}`).join(",");
      const data = await getTargetRebalance(id, str);
      setResults(data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  const runMPT = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getMPTRebalance(id, riskTolerance);
      setResults(data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  const tabClass = (t) =>
    `px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
      tab === t ? "bg-primary text-white" : "text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800"
    }`;

  return (
    <div className="space-y-6">
      <div className="flex gap-2">
        <button onClick={() => { setTab("target"); setResults(null); }} className={tabClass("target")}>Target-Based</button>
        <button onClick={() => { setTab("mpt"); setResults(null); }} className={tabClass("mpt")}>MPT Optimizer</button>
      </div>

      <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
        {tab === "target" ? (
          <div>
            <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-3">Set Target Allocation (%)</h3>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 mb-4">
              {Object.entries(targets).map(([ticker, pct]) => (
                <div key={ticker} className="flex items-center gap-2">
                  <span className="text-sm font-medium text-stone-700 dark:text-slate-300 w-16">{ticker}</span>
                  <input
                    type="number"
                    min="0"
                    max="100"
                    value={pct}
                    onChange={(e) => setTargets((t) => ({ ...t, [ticker]: Number(e.target.value) }))}
                    className="w-20 px-2 py-1 rounded border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
                  />
                  <span className="text-sm text-stone-500 dark:text-slate-400">%</span>
                </div>
              ))}
            </div>
            <p className="text-xs text-stone-500 dark:text-slate-400 mb-3">
              Total: {Object.values(targets).reduce((a, b) => a + b, 0)}% (must equal 100%)
            </p>
            <button onClick={runTarget} disabled={loading} className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light text-sm font-medium transition-colors disabled:opacity-50">
              {loading ? "Calculating..." : "Calculate Rebalance"}
            </button>
          </div>
        ) : (
          <div>
            <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-3">Risk Tolerance</h3>
            <div className="flex gap-3 mb-4">
              {["low", "medium", "high"].map((r) => (
                <button
                  key={r}
                  onClick={() => setRiskTolerance(r)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                    riskTolerance === r
                      ? "bg-primary text-white"
                      : "border border-stone-300 dark:border-slate-600 text-stone-600 dark:text-slate-400 hover:bg-stone-100 dark:hover:bg-slate-700"
                  }`}
                >
                  {r}
                </button>
              ))}
            </div>
            <button onClick={runMPT} disabled={loading} className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light text-sm font-medium transition-colors disabled:opacity-50">
              {loading ? "Optimizing..." : "Run Optimization"}
            </button>
          </div>
        )}

        {error && <p className="text-sm text-loss mt-3">{error}</p>}
      </div>

      {results && (
        <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
          <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-4">Recommendations</h3>
          <RebalancePanel recommendations={results} />
        </div>
      )}
    </div>
  );
}
