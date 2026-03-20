import { useParams, NavLink, Outlet, useNavigate } from "react-router-dom";
import { getHoldings } from "../api/client";
import { useApi } from "../hooks/useApi";
import HoldingsTable from "../components/HoldingsTable";

export default function PortfolioDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data: holdings, loading } = useApi(() => getHoldings(id), [id]);

  const tabClass = (path) => {
    const base = "px-4 py-2 text-sm font-medium rounded-lg transition-colors";
    // Simple active check
    const isActive = window.location.pathname === path;
    return isActive
      ? `${base} bg-primary text-white`
      : `${base} text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800`;
  };

  return (
    <div>
      <button
        onClick={() => navigate("/")}
        className="text-sm text-stone-500 dark:text-slate-400 hover:text-stone-700 dark:hover:text-slate-200 mb-4 flex items-center gap-1"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Back to Dashboard
      </button>

      <div className="flex gap-2 mb-6 flex-wrap">
        <NavLink
          to={`/portfolio/${id}`}
          end
          className={({ isActive }) =>
            `px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
              isActive ? "bg-primary text-white" : "text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800"
            }`
          }
        >
          Holdings
        </NavLink>
        <NavLink
          to={`/portfolio/${id}/transactions`}
          className={({ isActive }) =>
            `px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
              isActive ? "bg-primary text-white" : "text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800"
            }`
          }
        >
          Transactions
        </NavLink>
        <NavLink
          to={`/portfolio/${id}/analytics`}
          className={({ isActive }) =>
            `px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
              isActive ? "bg-primary text-white" : "text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800"
            }`
          }
        >
          Analytics
        </NavLink>
        <NavLink
          to={`/portfolio/${id}/rebalance`}
          className={({ isActive }) =>
            `px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
              isActive ? "bg-primary text-white" : "text-stone-600 hover:bg-stone-100 dark:text-slate-400 dark:hover:bg-slate-800"
            }`
          }
        >
          Rebalance
        </NavLink>
      </div>

      {/* Default view: Holdings */}
      {window.location.pathname === `/portfolio/${id}` && (
        <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
          <h2 className="text-lg font-semibold text-stone-800 dark:text-white mb-4">Holdings</h2>
          {loading ? (
            <p className="text-stone-500 dark:text-slate-400">Loading...</p>
          ) : (
            <HoldingsTable holdings={holdings} />
          )}
        </div>
      )}
    </div>
  );
}
