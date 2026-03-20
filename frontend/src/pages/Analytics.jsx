import { useParams } from "react-router-dom";
import { getAnalytics } from "../api/client";
import { useApi } from "../hooks/useApi";
import MetricsPanel from "../components/MetricsPanel";
import AllocationChart from "../components/AllocationChart";
import PerformanceChart from "../components/PerformanceChart";

export default function Analytics() {
  const { id } = useParams();
  const { data: analytics, loading, error } = useApi(() => getAnalytics(id), [id]);

  if (loading) return <div className="text-center py-12 text-stone-500 dark:text-slate-400">Loading analytics...</div>;
  if (error) return <div className="text-center py-12 text-stone-500 dark:text-slate-400">{error}</div>;

  return (
    <div className="space-y-6">
      <MetricsPanel analytics={analytics} />
      <div className="grid gap-6 lg:grid-cols-2">
        <AllocationChart allocation={analytics?.allocation} />
        <PerformanceChart portfolioId={id} />
      </div>
    </div>
  );
}
