export default function TransactionList({ transactions, onDelete }) {
  if (!transactions?.length) {
    return <p className="text-stone-500 dark:text-slate-400 text-sm py-4">No transactions yet.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-stone-200 dark:border-slate-700 text-left">
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Date</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Type</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Ticker</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Shares</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Price</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400 text-right">Total</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Notes</th>
            <th className="py-3 px-3"></th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((t) => (
            <tr key={t.id} className="border-b border-stone-100 dark:border-slate-800 hover:bg-stone-50 dark:hover:bg-slate-800/50">
              <td className="py-3 px-3 text-stone-700 dark:text-slate-300">{t.transaction_date}</td>
              <td className="py-3 px-3">
                <span
                  className={`px-2 py-0.5 rounded text-xs font-medium ${
                    t.transaction_type === "BUY"
                      ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                      : "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                  }`}
                >
                  {t.transaction_type}
                </span>
              </td>
              <td className="py-3 px-3 font-medium text-stone-800 dark:text-white">{t.ticker}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">{t.shares}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">${t.price_per_share.toFixed(2)}</td>
              <td className="py-3 px-3 text-right text-stone-700 dark:text-slate-300">
                ${(t.shares * t.price_per_share).toFixed(2)}
              </td>
              <td className="py-3 px-3 text-stone-500 dark:text-slate-400 text-xs max-w-32 truncate">{t.notes}</td>
              <td className="py-3 px-3">
                <button
                  onClick={() => onDelete(t.id)}
                  className="text-stone-400 hover:text-red-500 dark:text-slate-500 dark:hover:text-red-400"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
