const MetricCard = ({ label, value, color }) => (
  <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-4">
    <p className="text-xs font-medium text-stone-500 dark:text-slate-400 uppercase tracking-wide">{label}</p>
    <p className={`text-xl font-bold mt-1 ${color || "text-stone-800 dark:text-white"}`}>{value}</p>
  </div>
);

export default function MetricsPanel({ analytics }) {
  if (!analytics) return null;

  const fmt = (v, suffix = "") => (v != null ? `${v.toFixed(2)}${suffix}` : "N/A");
  const fmtDollar = (v) => (v != null ? `$${v.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "N/A");
  const gainColor = (v) => (v >= 0 ? "text-gain dark:text-gain-light" : "text-loss dark:text-loss-light");

  return (
    <div className="grid gap-4 grid-cols-2 lg:grid-cols-4">
      <MetricCard label="Total Value" value={fmtDollar(analytics.total_value)} />
      <MetricCard label="Total Return" value={`${fmt(analytics.total_return_pct, "%")}`} color={gainColor(analytics.total_return_pct)} />
      <MetricCard label="Unrealized G/L" value={fmtDollar(analytics.unrealized_gain)} color={gainColor(analytics.unrealized_gain)} />
      <MetricCard label="Realized G/L" value={fmtDollar(analytics.realized_gain)} color={gainColor(analytics.realized_gain)} />
      <MetricCard label="Sharpe Ratio" value={fmt(analytics.risk_metrics?.sharpe_ratio)} />
      <MetricCard label="Volatility" value={fmt(analytics.risk_metrics?.annualized_volatility ? analytics.risk_metrics.annualized_volatility * 100 : null, "%")} />
      <MetricCard label="Max Drawdown" value={fmt(analytics.risk_metrics?.max_drawdown ? analytics.risk_metrics.max_drawdown * 100 : null, "%")} color="text-loss dark:text-loss-light" />
      <MetricCard label="Beta" value={fmt(analytics.risk_metrics?.beta)} />
    </div>
  );
}
