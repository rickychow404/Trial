import { getReportDownloadUrl } from "../api/client";

export default function ReportList({ reports }) {
  if (!reports?.length) {
    return <p className="text-stone-500 dark:text-slate-400 text-sm py-4">No reports generated yet.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-stone-200 dark:border-slate-700 text-left">
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Filename</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Generated</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Type</th>
            <th className="py-3 px-3 font-medium text-stone-500 dark:text-slate-400">Emailed</th>
            <th className="py-3 px-3"></th>
          </tr>
        </thead>
        <tbody>
          {reports.map((r) => (
            <tr key={r.id} className="border-b border-stone-100 dark:border-slate-800 hover:bg-stone-50 dark:hover:bg-slate-800/50">
              <td className="py-3 px-3 font-medium text-stone-800 dark:text-white">{r.filename}</td>
              <td className="py-3 px-3 text-stone-600 dark:text-slate-400">
                {new Date(r.generated_at).toLocaleString()}
              </td>
              <td className="py-3 px-3 text-stone-600 dark:text-slate-400">{r.report_type}</td>
              <td className="py-3 px-3">
                {r.emailed ? (
                  <span className="text-gain text-xs font-medium">Yes</span>
                ) : (
                  <span className="text-stone-400 text-xs">No</span>
                )}
              </td>
              <td className="py-3 px-3">
                <a
                  href={getReportDownloadUrl(r.id)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary hover:text-primary-light text-sm font-medium"
                >
                  Download
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
