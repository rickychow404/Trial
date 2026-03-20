import { useState } from "react";
import { getPortfolios, createPortfolio, deletePortfolio } from "../api/client";
import { useApi } from "../hooks/useApi";
import PortfolioCard from "../components/PortfolioCard";

export default function Dashboard() {
  const { data: portfolios, loading, refetch } = useApi(getPortfolios);
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    await createPortfolio({ name: name.trim(), description: description.trim() || null });
    setName("");
    setDescription("");
    setShowForm(false);
    refetch();
  };

  const handleDelete = async (id) => {
    await deletePortfolio(id);
    refetch();
  };

  if (loading) return <div className="text-center py-12 text-stone-500 dark:text-slate-400">Loading...</div>;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-stone-800 dark:text-white">My Portfolios</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light transition-colors text-sm font-medium"
        >
          {showForm ? "Cancel" : "+ New Portfolio"}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5 mb-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-stone-600 dark:text-slate-300 mb-1">Name</label>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Growth Portfolio"
                className="w-full px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white focus:ring-2 focus:ring-primary focus:border-transparent outline-none"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-stone-600 dark:text-slate-300 mb-1">Description</label>
              <input
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Optional description"
                className="w-full px-3 py-2 rounded-lg border border-stone-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-stone-800 dark:text-white focus:ring-2 focus:ring-primary focus:border-transparent outline-none"
              />
            </div>
          </div>
          <button type="submit" className="mt-4 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-light transition-colors text-sm font-medium">
            Create Portfolio
          </button>
        </form>
      )}

      {portfolios?.length === 0 ? (
        <div className="text-center py-16 text-stone-500 dark:text-slate-400">
          <p className="text-lg">No portfolios yet</p>
          <p className="text-sm mt-1">Create your first portfolio to get started.</p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {portfolios?.map((p) => (
            <PortfolioCard key={p.id} portfolio={p} onDelete={handleDelete} />
          ))}
        </div>
      )}
    </div>
  );
}
