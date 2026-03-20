import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

const COLORS = [
  "#2563EB", "#D97706", "#16A34A", "#DC2626", "#8B5CF6",
  "#EC4899", "#06B6D4", "#F59E0B", "#10B981", "#EF4444",
  "#6366F1", "#14B8A6", "#F97316", "#84CC16",
];

export default function AllocationChart({ allocation }) {
  if (!allocation?.length) return null;

  const data = allocation.map((a) => ({
    name: a.ticker,
    value: a.percentage,
    amount: a.value,
  }));

  return (
    <div className="bg-white dark:bg-slate-800 rounded-xl border border-stone-200 dark:border-slate-700 p-5">
      <h3 className="text-sm font-semibold text-stone-700 dark:text-slate-300 mb-4">Allocation</h3>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={100}
            paddingAngle={2}
            dataKey="value"
          >
            {data.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value, name, props) => [`${value.toFixed(1)}% ($${props.payload.amount.toFixed(0)})`, name]}
            contentStyle={{
              backgroundColor: "var(--tw-bg-opacity, 1) ? #1E293B : #FFFFFF",
              border: "1px solid #334155",
              borderRadius: "8px",
              fontSize: "12px",
            }}
          />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
