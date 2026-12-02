import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart2,
  FileDown,
  FileText,
  Layers,
  Plus,
  TrendingUp,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useAnalyses } from "../hooks/useAnalyses";
import { downloadAnalysisReport, extractErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";
import { getScoreTier } from "../components/ScoreRing";

export default function DashboardPage() {
  const { analyses, stats, loading, error } = useAnalyses();
  const { addToast } = useToast();

  const recentAnalyses = analyses.slice(0, 5);
  const topSkillName = stats.top_skills?.[0]?.skill || "—";

  const handleDownload = async (item) => {
    try {
      await downloadAnalysisReport(item.id, item.filename);
      addToast("PDF report downloaded.", "success");
    } catch (err) {
      addToast(extractErrorMessage(err, "Failed to download report."), "error");
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 fade-in-up">
      {/* Welcome Banner */}
      <div className="flex flex-col gap-4 rounded-2xl bg-gradient-to-r from-navy-900 via-navy-800 to-brand-700 p-6 text-white shadow-elevated sm:flex-row sm:items-center sm:justify-between sm:p-8">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-cyanaccent-400">
            Analytics Workspace
          </span>
          <h1 className="mt-1 text-2xl font-extrabold sm:text-3xl">
            Resume Intelligence Dashboard
          </h1>
          <p className="mt-1.5 text-sm text-slate-300 max-w-xl">
            Track compatibility scores, most frequently detected skills, and
            recent resume evaluations at a glance.
          </p>
        </div>
        <Link
          to="/upload"
          className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-cyanaccent-500 px-5 py-3 text-sm font-bold text-navy-950 shadow-sm hover:bg-cyanaccent-400 transition-colors"
        >
          <Plus className="h-4 w-4" />
          Quick Upload Resume
        </Link>
      </div>

      {error && (
        <div className="mt-6 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {/* KPI Cards */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Total Resumes Analyzed
            </span>
            <div className="rounded-lg bg-brand-50 p-2 text-brand-600">
              <FileText className="h-4 w-4" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-navy-900">
            {loading ? "…" : stats.total_analyses}
          </p>
          <p className="mt-1 text-xs text-slate-500">Saved in SQLite history</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Average Resume Score
            </span>
            <div className="rounded-lg bg-cyan-50 p-2 text-cyanaccent-600">
              <TrendingUp className="h-4 w-4" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-navy-900">
            {loading ? "…" : `${stats.average_score}`}
            <span className="text-base font-medium text-slate-400"> / 100</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Across all stored reports</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Highest Score Achieved
            </span>
            <div className="rounded-lg bg-emerald-50 p-2 text-emerald-600">
              <Award className="h-4 w-4" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-navy-900">
            {loading ? "…" : `${stats.best_score}`}
            <span className="text-base font-medium text-slate-400"> / 100</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Peak compatibility benchmark</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Top Detected Skill
            </span>
            <div className="rounded-lg bg-indigo-50 p-2 text-indigo-600">
              <Layers className="h-4 w-4" />
            </div>
          </div>
          <p className="mt-3 text-2xl font-extrabold text-navy-900 truncate">
            {loading ? "…" : topSkillName}
          </p>
          <p className="mt-1 text-xs text-slate-500">Most common across uploads</p>
        </div>
      </div>

      {/* Main Content Grid: Chart + Recent Analyses */}
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Skill Analysis Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-5">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-navy-900">
                Top Extracted Skills
              </h2>
              <p className="text-xs text-slate-500">
                Frequency of recognized skills across analyzed resumes
              </p>
            </div>
            <BarChart2 className="h-5 w-5 text-brand-600" />
          </div>

          <div className="mt-6 h-72">
            {stats.top_skills && stats.top_skills.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={stats.top_skills.slice(0, 7)}
                  layout="vertical"
                  margin={{ top: 4, right: 16, left: 10, bottom: 4 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" horizontal={false} />
                  <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12, fill: "#64748B" }} />
                  <YAxis
                    dataKey="skill"
                    type="category"
                    width={105}
                    tick={{ fontSize: 12, fill: "#1E293B", fontWeight: 500 }}
                  />
                  <Tooltip
                    contentStyle={{
                      borderRadius: "10px",
                      borderColor: "#E2E8F0",
                      fontSize: "12px",
                    }}
                  />
                  <Bar dataKey="count" name="Resumes" fill="#2563EB" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 text-center p-6">
                <BarChart2 className="h-8 w-8 text-slate-300" />
                <p className="mt-2 text-sm font-semibold text-slate-600">
                  No skill data yet
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Analyze your first resume to populate skill insights.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Recent Analyses */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-7">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-navy-900">
                Recent Analyses
              </h2>
              <p className="text-xs text-slate-500">
                Latest uploaded resumes and compatibility scores
              </p>
            </div>
            <Link
              to="/history"
              className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 hover:text-brand-700"
            >
              View all
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="mt-5">
            {loading ? (
              <div className="space-y-3">
                {[1, 2, 3].map((i) => (
                  <div
                    key={i}
                    className="h-16 animate-pulse rounded-xl bg-slate-100"
                  />
                ))}
              </div>
            ) : recentAnalyses.length === 0 ? (
              <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 py-12 px-6 text-center">
                <FileText className="h-9 w-9 text-slate-300" />
                <p className="mt-3 text-sm font-semibold text-slate-700">
                  No resume analyses found
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Upload a PDF or DOCX resume to generate your first compatibility report.
                </p>
                <Link
                  to="/upload"
                  className="mt-4 inline-flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-2 text-xs font-semibold text-white hover:bg-brand-700"
                >
                  Analyze Resume Now
                </Link>
              </div>
            ) : (
              <div className="divide-y divide-slate-100">
                {recentAnalyses.map((item) => {
                  const tier = getScoreTier(item.overall_score);
                  return (
                    <div
                      key={item.id}
                      className="flex flex-col gap-3 py-3.5 sm:flex-row sm:items-center sm:justify-between"
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="truncate text-sm font-bold text-navy-900">
                            {item.filename}
                          </span>
                          <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold uppercase text-slate-600">
                            {item.file_type}
                          </span>
                        </div>
                        <p className="mt-0.5 text-xs text-slate-500 truncate">
                          {item.target_job_role} ·{" "}
                          {item.created_at
                            ? new Date(item.created_at).toLocaleString()
                            : ""}
                        </p>
                      </div>

                      <div className="flex items-center gap-2.5 shrink-0">
                        <span
                          className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-bold ring-1 ring-inset ${tier.bg} ${tier.text} ${tier.ring}`}
                        >
                          {item.overall_score} / 100
                        </span>
                        <button
                          type="button"
                          onClick={() => handleDownload(item)}
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50 hover:text-brand-600"
                          title="Download PDF Report"
                          aria-label={`Download PDF report for ${item.filename}`}
                        >
                          <FileDown className="h-4 w-4" />
                        </button>
                        <Link
                          to={`/analyses/${item.id}`}
                          className="rounded-lg bg-navy-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-brand-600 transition-colors"
                        >
                          View Report
                        </Link>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
