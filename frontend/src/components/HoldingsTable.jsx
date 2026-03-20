export default function HoldingsTable({ holdings }) {
  if (!holdings?.length) {
    return <p className="text-stone-500 dark:text-slate-400 text-sm py-4">No holdings yet. Add buy transactions to see holdings.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-stone-200 dark:border-slate-700 text-left">
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Ticker</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Shares</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Avg Cost</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Invested</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Realized G/L</th>
          </tr>
        </thead>
        <tbody>
          {holdings.map((h) => (
            <tr key={h.ticker} className="border-b border-stone-100 dark:border-slate-800 hover:bg-stone-50 dark:hover:bg-slate-800/50">
              <td className="py-3 px-3 font-medium text-stone-800 dark:text-white">{h.ticker}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">{h.total_shares.toFixed(2)}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">${h.avg_cost_basis.toFixed(2)}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">${h.total_invested.toFixed(2)}</td>
              <td className={`py-3 px-3 text-right font-medium ${h.realized_gain >= 0 ? "text-gain dark:text-gain-light" : "text-loss dark:text-loss-light"}`}>
                ${h.realized_gain.toFixed(2)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
