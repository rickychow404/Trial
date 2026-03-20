import { useState } from "react";

export default function TransactionForm({ onSubmit }) {
  const [form, setForm] = useState({
    ticker: "",
    transaction_type: "BUY",
    shares: "",
    price_per_share: "",
    transaction_date: new Date().toISOString().split("T")[0],
    notes: "",
  });
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await onSubmit({
        ...form,
        shares: parseFloat(form.shares),
        price_per_share: parseFloat(form.price_per_share),
      });
      setForm((f) => ({ ...f, ticker: "", shares: "", price_per_share: "", notes: "" }));
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
      <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-3">Add Transaction</h3>
      {error && <p className="text-sm text-loss mb-3">{error}</p>}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <input
          value={form.ticker}
          onChange={(e) => setForm((f) => ({ ...f, ticker: e.target.value }))}
          placeholder="Ticker (e.g. AAPL)"
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
          required
        />
        <select
          value={form.transaction_type}
          onChange={(e) => setForm((f) => ({ ...f, transaction_type: e.target.value }))}
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
        >
          <option value="BUY">Buy</option>
          <option value="SELL">Sell</option>
        </select>
        <input
          type="number"
          step="any"
          min="0.0001"
          value={form.shares}
          onChange={(e) => setForm((f) => ({ ...f, shares: e.target.value }))}
          placeholder="Shares"
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
          required
        />
        <input
          type="number"
          step="any"
          min="0.01"
          value={form.price_per_share}
          onChange={(e) => setForm((f) => ({ ...f, price_per_share: e.target.value }))}
          placeholder="Price per share"
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
          required
        />
        <input
          type="date"
          value={form.transaction_date}
          onChange={(e) => setForm((f) => ({ ...f, transaction_date: e.target.value }))}
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary"
          required
        />
        <input
          value={form.notes}
          onChange={(e) => setForm((f) => ({ ...f, notes: e.target.value }))}
          placeholder="Notes (optional)"
          className="px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white text-sm outline-none focus:ring-2 focus:ring-primary sm:col-span-2"
        />
      </div>
      <button type="submit" className="mt-3 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light text-sm font-medium transition-colors">
        Add {form.transaction_type === "BUY" ? "Buy" : "Sell"}
      </button>
    </form>
  );
}
