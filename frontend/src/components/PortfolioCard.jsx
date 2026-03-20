import { useNavigate } from "react-router-dom";

export default function PortfolioCard({ portfolio, onDelete }) {
  const navigate = useNavigate();

  return (
    <div
      onClick={() => navigate(`/portfolio/${portfolio.id}`)}
      className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5 cursor-pointer hover:shadow-md transition-shadow"
    >
      <div className="flex justify-between items-start mb-3">
        <div>
          <h3 className="font-semibold text-stone-800 dark:text-white text-lg">
            {portfolio.name}
          </h3>
          {portfolio.description && (
            <p className="text-sm text-stone-500 dark:text-slate-400 mt-1">
              {portfolio.description}
            </p>
          )}
        </div>
        <button
          onClick={(e) => {
            e.stopPropagation();
            if (confirm("Delete this portfolio?")) onDelete(portfolio.id);
          }}
          className="text-stone-400 hover:text-red-500 dark:text-slate-500 dark:hover:text-red-400 p-1"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>
      </div>
      <div className="flex gap-4 text-sm">
        <span className="text-stone-500 dark:text-slate-400">
          {portfolio.holdings_count || 0} holdings
        </span>
        {portfolio.total_value != null && (
          <span className="font-medium text-stone-700 dark:text-slate-200">
            ${portfolio.total_value?.toLocaleString(undefined, { minimumFractionDigits: 2 })}
          </span>
        )}
      </div>
    </div>
  );
}
