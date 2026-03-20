import { useParams } from "react-router-dom";
import { getTransactions, addTransaction, deleteTransaction } from "../api/client";
import { useApi } from "../hooks/useApi";
import TransactionForm from "../components/TransactionForm";
import TransactionList from "../components/TransactionList";

export default function Transactions() {
  const { id } = useParams();
  const { data: transactions, loading, refetch } = useApi(() => getTransactions(id), [id]);

  const handleAdd = async (data) => {
    await addTransaction(id, data);
    refetch();
  };

  const handleDelete = async (txnId) => {
    await deleteTransaction(txnId);
    refetch();
  };

  return (
    <div className="space-y-6">
      <TransactionForm onSubmit={handleAdd} />
      <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
        <h2 className="text-lg font-semibold text-stone-800 dark:text-white mb-4">Transaction History</h2>
        {loading ? (
          <p className="text-stone-500 dark:text-slate-400">Loading...</p>
        ) : (
          <TransactionList transactions={transactions} onDelete={handleDelete} />
        )}
      </div>
    </div>
  );
}
