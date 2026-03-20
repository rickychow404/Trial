export default function RebalancePanel({ recommendations }) {
  if (!recommendations?.length) return null;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-stone-200 dark:border-slate-700 text-left">
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Ticker</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Current %</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Target %</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Action</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Shares</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Est. Value</th>
          </tr>
        </thead>
        <tbody>
          {recommendations.map((r) => (
            <tr key={r.ticker} className="border-b border-stone-100 dark:border-slate-800">
              <td className="py-3 px-3 font-medium text-stone-800 dark:text-white">{r.ticker}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">{r.current_pct}%</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">{r.target_pct}%</td>
              <td className="py-3 px-3">
                <span
                  className={`px-2 py-0.5 rounded text-xs font-medium ${
                    r.action === "BUY"
                      ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                      : "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                  }`}
                >
                  {r.action}
                </span>
              </td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">{r.shares}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">${r.estimated_value.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
