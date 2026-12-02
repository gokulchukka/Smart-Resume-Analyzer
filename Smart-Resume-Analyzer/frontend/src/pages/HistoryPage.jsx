import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Eye,
  FileDown,
  FileText,
  Plus,
  Search,
  Trash2,
} from "lucide-react";
import ConfirmModal from "../components/ConfirmModal";
import { getScoreTier } from "../components/ScoreRing";
import { useAnalyses } from "../hooks/useAnalyses";
import { useToast } from "../hooks/useToast";
import { downloadAnalysisReport, extractErrorMessage } from "../services/api";

export default function HistoryPage() {
  const { analyses, loading, error, remove } = useAnalyses();
  const { addToast } = useToast();

  const [query, setQuery] = useState("");
  const [targetDelete, setTargetDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return analyses;
    return analyses.filter(
      (a) =>
        a.filename.toLowerCase().includes(q) ||
        (a.target_job_role || "").toLowerCase().includes(q)
    );
  }, [analyses, query]);

  const handleConfirmDelete = async () => {
    if (!targetDelete) return;
    setDeleting(true);
    try {
      await remove(targetDelete.id);
      addToast(`Deleted analysis for ${targetDelete.filename}.`, "success");
      setTargetDelete(null);
    } catch (err) {
      addToast(extractErrorMessage(err, "Failed to delete analysis."), "error");
    } finally {
      setDeleting(false);
    }
  };

  const handleDownload = async (item) => {
    try {
      await downloadAnalysisReport(item.id, item.filename);
      addToast("PDF report downloaded.", "success");
    } catch (err) {
      addToast(extractErrorMessage(err, "Failed to download PDF."), "error");
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 fade-in-up">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-brand-600">
            Saved Reports
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">
            Analysis History
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Review previous resume evaluations, download PDF reports, or remove
            old records.
          </p>
        </div>

        <Link
          to="/upload"
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-bold text-white shadow-sm hover:bg-brand-700"
        >
          <Plus className="h-4 w-4" />
          New Analysis
        </Link>
      </div>

      {/* Search Bar */}
      <div className="mt-6 flex items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter by filename or target job role..."
            className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pl-10 pr-4 text-sm text-navy-900 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
          />
        </div>
        <span className="text-xs font-medium text-slate-500">
          {filtered.length} {filtered.length === 1 ? "record" : "records"}
        </span>
      </div>

      {error && (
        <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {/* History Table */}
      <div className="mt-6 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-card">
        {loading ? (
          <div className="p-6 space-y-3">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                className="h-14 animate-pulse rounded-xl bg-slate-100"
              />
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="py-16 px-6 text-center">
            <FileText className="mx-auto h-10 w-10 text-slate-300" />
            <h2 className="mt-3 text-base font-bold text-navy-900">
              {analyses.length === 0
                ? "No analyses recorded yet"
                : "No matching records"}
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              {analyses.length === 0
                ? "Upload your first resume to start building your evaluation history."
                : "Try adjusting your search filter."}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
              <thead className="bg-slate-50 text-xs font-bold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-6 py-3.5">Resume Filename</th>
                  <th className="px-6 py-3.5">Target Job Role</th>
                  <th className="px-6 py-3.5">Date &amp; Time</th>
                  <th className="px-6 py-3.5">Score</th>
                  <th className="px-6 py-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((item) => {
                  const tier = getScoreTier(item.overall_score);
                  return (
                    <tr
                      key={item.id}
                      className="hover:bg-slate-50/80 transition-colors"
                    >
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2.5">
                          <span className="font-bold text-navy-900">
                            {item.filename}
                          </span>
                          <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold uppercase text-slate-600">
                            {item.file_type}
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-slate-700">
                        {item.target_job_role}
                      </td>
                      <td className="px-6 py-4 text-xs text-slate-500 whitespace-nowrap">
                        {item.created_at
                          ? new Date(item.created_at).toLocaleString()
                          : "—"}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span
                          className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-bold ring-1 ring-inset ${tier.bg} ${tier.text} ${tier.ring}`}
                        >
                          {item.overall_score} / 100
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right whitespace-nowrap">
                        <div className="inline-flex items-center gap-2">
                          <Link
                            to={`/analyses/${item.id}`}
                            className="inline-flex items-center gap-1 rounded-lg bg-navy-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-brand-600 transition-colors"
                          >
                            <Eye className="h-3.5 w-3.5" />
                            View
                          </Link>
                          <button
                            type="button"
                            onClick={() => handleDownload(item)}
                            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                            title="Download PDF Report"
                          >
                            <FileDown className="h-3.5 w-3.5" />
                            PDF
                          </button>
                          <button
                            type="button"
                            onClick={() => setTargetDelete(item)}
                            className="inline-flex items-center rounded-lg border border-rose-200 bg-white p-1.5 text-rose-600 hover:bg-rose-50"
                            title="Delete analysis"
                            aria-label={`Delete ${item.filename}`}
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <ConfirmModal
        open={Boolean(targetDelete)}
        title="Delete Analysis Record"
        message={
          targetDelete
            ? `Are you sure you want to permanently remove the analysis report for "${targetDelete.filename}"?`
            : ""
        }
        loading={deleting}
        onCancel={() => setTargetDelete(null)}
        onConfirm={handleConfirmDelete}
      />
    </div>
  );
}
