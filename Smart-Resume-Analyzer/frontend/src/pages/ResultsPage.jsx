import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  CheckCircle2,
  CheckSquare,
  FileDown,
  Info,
  Layers,
  ShieldAlert,
  Sparkles,
  Square,
  Target,
  XCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import ScoreRing from "../components/ScoreRing";
import {
  downloadAnalysisReport,
  extractErrorMessage,
  fetchAnalysisById,
} from "../services/api";
import { useToast } from "../hooks/useToast";

const PRIORITY_STYLES = {
  high: "bg-rose-50 text-rose-700 border-rose-200",
  medium: "bg-amber-50 text-amber-700 border-amber-200",
  low: "bg-sky-50 text-sky-700 border-sky-200",
};

export default function ResultsPage() {
  const { id } = useParams();
  const { addToast } = useToast();

  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [downloading, setDownloading] = useState(false);
  const [checkedTasks, setCheckedTasks] = useState({});

  useEffect(() => {
    try {
      const saved = localStorage.getItem(`sra_checklist_${id}`);
      setCheckedTasks(saved ? JSON.parse(saved) : {});
    } catch {
      setCheckedTasks({});
    }
  }, [id]);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const data = await fetchAnalysisById(id);
        if (!cancelled) {
          setAnalysis(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(extractErrorMessage(err, "Could not load analysis report."));
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [id]);

  const handleDownloadPdf = async () => {
    if (!analysis) return;
    setDownloading(true);
    try {
      await downloadAnalysisReport(analysis.id, analysis.filename);
      addToast("PDF report downloaded.", "success");
    } catch (err) {
      addToast(extractErrorMessage(err, "Failed to download PDF."), "error");
    } finally {
      setDownloading(false);
    }
  };

  const toggleChecklistItem = (index) => {
    setCheckedTasks((prev) => {
      const next = { ...prev, [index]: !prev[index] };
      try {
        localStorage.setItem(`sra_checklist_${id}`, JSON.stringify(next));
      } catch {
        // Ignore storage quota errors
      }
      return next;
    });
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="space-y-4">
          <div className="h-32 animate-pulse rounded-2xl bg-slate-200" />
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="h-44 animate-pulse rounded-2xl bg-slate-200" />
            <div className="h-44 animate-pulse rounded-2xl bg-slate-200" />
            <div className="h-44 animate-pulse rounded-2xl bg-slate-200" />
          </div>
        </div>
      </div>
    );
  }

  if (error || !analysis) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <AlertTriangle className="mx-auto h-10 w-10 text-rose-500" />
        <h1 className="mt-3 text-xl font-bold text-navy-900">
          Report Unavailable
        </h1>
        <p className="mt-2 text-sm text-slate-600">{error}</p>
        <Link
          to="/history"
          className="mt-6 inline-flex items-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to History
        </Link>
      </div>
    );
  }

  const breakdownComponents = (analysis.score_breakdown?.components || []).map(
    (c) => ({
      ...c,
      chartScore: c.score ?? 0,
    })
  );
  const sectionsList = Object.values(analysis.detected_sections || {});
  const expIndicators = analysis.experience_indicators || {};
  const matchedSkillsDetailed = expIndicators.matched_skills || [];
  const missingSkillsDetailed = expIndicators.missing_skills || [];
  const checklist = analysis.checklist || [];
  const completedCount = checklist.filter((_, idx) => checkedTasks[idx]).length;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 fade-in-up">
      {/* Top Action Bar */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            to="/history"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-brand-600"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to History
          </Link>
          <h1 className="mt-1 text-2xl font-extrabold text-navy-900 sm:text-3xl">
            {analysis.filename}
          </h1>
            <p className="mt-1 text-sm text-slate-500">
            Target Role:{" "}
            <span className="font-semibold text-navy-800">
              {analysis.target_job_role}
            </span>{" "}
            · Analyzed{" "}
            {analysis.created_at
              ? new Date(analysis.created_at).toLocaleString()
              : ""}
            {" · "}
            <span className="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
              {expIndicators.feedback_mode === "nlp_rules_plus_llm"
                ? "Engine: NLP + OpenAI LLM"
                : "Engine: NLP & Rule-Based"}
            </span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Link
            to="/upload"
            className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            Analyze Another
          </Link>
          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={downloading}
            className="inline-flex items-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-bold text-white shadow-sm hover:bg-brand-700 disabled:opacity-60"
          >
            <FileDown className="h-4 w-4" />
            {downloading ? "Preparing PDF..." : "Download PDF Report"}
          </button>
        </div>
      </div>

      {/* Top Score & Metric Summary */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="flex flex-col items-center justify-center rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-4">
          <ScoreRing
            score={analysis.overall_score}
            label={
              analysis.has_job_description
                ? "Overall Compatibility Score"
                : "Resume Readiness Score"
            }
          />
          <p className="mt-3 text-center text-xs text-slate-500 leading-relaxed">
            {analysis.has_job_description
              ? "Weighted across section completeness, job keyword alignment, skills alignment, and content quality."
              : "No job description provided — scored from Section Completeness and Content Quality only."}
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3 lg:col-span-8">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Section Completeness
              </span>
              <Layers className="h-4 w-4 text-brand-600" />
            </div>
            <div>
              <p className="text-3xl font-extrabold text-navy-900">
                {analysis.section_completeness_pct}%
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {sectionsList.filter((s) => s.detected).length} of{" "}
                {sectionsList.length} standard sections detected
              </p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Job Description Match
              </span>
              <Target className="h-4 w-4 text-cyanaccent-600" />
            </div>
            <div>
              <p className="text-3xl font-extrabold text-navy-900">
                {analysis.job_match_pct !== null
                  ? `${analysis.job_match_pct}%`
                  : "N/A"}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {analysis.has_job_description
                  ? `${analysis.matched_keywords?.length || 0} matched / ${
                      (analysis.matched_keywords?.length || 0) +
                      (analysis.missing_keywords?.length || 0)
                    } JD terms`
                  : "Not calculated (no JD supplied)"}
              </p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card flex flex-col justify-between">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Skills Match
              </span>
              <Award className="h-4 w-4 text-emerald-600" />
            </div>
            <div>
              <p className="text-3xl font-extrabold text-navy-900">
                {analysis.skills_match_pct !== null
                  ? `${analysis.skills_match_pct}%`
                  : "N/A"}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {analysis.has_job_description
                  ? "Proficiency-weighted JD skill alignment"
                  : `${
                      analysis.extracted_skills?.all_skills?.length || 0
                    } skills detected in resume`}
              </p>
            </div>
          </div>

          {/* Transparent Score Calculation Formula Box */}
          <div className="sm:col-span-3 rounded-2xl border border-blue-100 bg-brand-50/50 p-5">
            <div className="flex items-start gap-3">
              <Info className="h-5 w-5 shrink-0 text-brand-600 mt-0.5" />
              <div>
                <h2 className="text-sm font-bold text-navy-900">
                  Transparent Score Calculation
                </h2>
                <p className="mt-1 text-xs text-slate-700 leading-relaxed">
                  {analysis.score_breakdown?.explanation}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Score Breakdown Chart + Detected Sections */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-6">
          <h2 className="text-base font-bold text-navy-900">
            Score Component Breakdown
          </h2>
          <p className="text-xs text-slate-500">
            Individual metric performance and configured weights
          </p>

          <div className="mt-4 h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={breakdownComponents}
                margin={{ top: 10, right: 16, left: -10, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis
                  dataKey="label"
                  tick={{ fontSize: 11, fill: "#475569" }}
                  interval={0}
                  tickFormatter={(v) => v.split(" ").slice(0, 2).join(" ")}
                />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#64748B" }} />
                <Tooltip
                  formatter={(val, _name, props) =>
                    props.payload.score === null
                      ? ["Not Calculated (No JD)", "Score"]
                      : [`${val}% (Weight: ${props.payload.weight}%)`, "Score"]
                  }
                />
                <Bar dataKey="chartScore" radius={[6, 6, 0, 0]}>
                  {breakdownComponents.map((entry) => (
                    <Cell
                      key={entry.key}
                      fill={
                        entry.score === null
                          ? "#CBD5E1"
                          : entry.score >= 75
                          ? "#059669"
                          : entry.score >= 50
                          ? "#2563EB"
                          : "#D97706"
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 space-y-2.5">
            {breakdownComponents.map((c) => (
              <div
                key={c.key}
                className="flex items-start justify-between gap-4 rounded-xl bg-slate-50 px-3.5 py-2.5 text-xs"
              >
                <div>
                  <span className="font-bold text-navy-900">{c.label}</span>
                  <span className="ml-2 text-slate-500">
                    (Weight: {c.weight}%)
                  </span>
                  <p className="mt-0.5 text-slate-600">{c.rationale}</p>
                </div>
                <span className="font-extrabold text-navy-900 shrink-0">
                  {c.score !== null ? `${c.score}%` : "N/A"}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Detected Sections */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-6">
          <h2 className="text-base font-bold text-navy-900">
            Detected Resume Sections (9 Standard Categories)
          </h2>
          <p className="text-xs text-slate-500">
            Structural completeness verified during document parsing
          </p>

          <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            {sectionsList.map((sec) => (
              <div
                key={sec.key}
                className={`flex items-start gap-2.5 rounded-xl border p-3 ${
                  sec.detected
                    ? "border-emerald-200 bg-emerald-50/40"
                    : "border-rose-200 bg-rose-50/40"
                }`}
              >
                {sec.detected ? (
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600 mt-0.5" />
                ) : (
                  <XCircle className="h-4 w-4 shrink-0 text-rose-500 mt-0.5" />
                )}
                <div className="min-w-0">
                  <p className="text-xs font-bold text-navy-900">{sec.label}</p>
                  <p className="text-[11px] text-slate-600 truncate">
                    {sec.detail}
                  </p>
                </div>
              </div>
            ))}
          </div>

          {/* Content Quality Snapshot */}
          <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Content Quality Indicators
            </h3>
            <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4 text-center">
              <div className="rounded-lg bg-white p-2.5 border border-slate-200">
                <p className="text-lg font-extrabold text-navy-900">
                  {analysis.quality_metrics?.word_count ?? 0}
                </p>
                <p className="text-[11px] text-slate-500">Words</p>
              </div>
              <div className="rounded-lg bg-white p-2.5 border border-slate-200">
                <p className="text-lg font-extrabold text-navy-900">
                  {analysis.quality_metrics?.action_verbs_count ?? 0}
                </p>
                <p className="text-[11px] text-slate-500">Action Verbs</p>
              </div>
              <div className="rounded-lg bg-white p-2.5 border border-slate-200">
                <p className="text-lg font-extrabold text-navy-900">
                  {analysis.quality_metrics?.quantified_achievements_count ?? 0}
                </p>
                <p className="text-[11px] text-slate-500">Metrics</p>
              </div>
              <div className="rounded-lg bg-white p-2.5 border border-slate-200">
                <p className="text-lg font-extrabold text-navy-900">
                  {analysis.quality_metrics?.bullet_count ?? 0}
                </p>
                <p className="text-[11px] text-slate-500">Bullets</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Keywords & Skills Alignment */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card">
          <h2 className="text-base font-bold text-navy-900">
            {analysis.has_job_description
              ? "Matched Keywords & Verified Skills"
              : "Extracted Resume Skills"}
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            {expIndicators.proficiency_note}
          </p>

          {analysis.has_job_description ? (
            <>
              <div className="mt-4">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Matched Keywords ({analysis.matched_keywords?.length || 0})
                </h3>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(analysis.matched_keywords || []).length > 0 ? (
                    analysis.matched_keywords.map((kw) => (
                      <span
                        key={kw}
                        className="inline-flex items-center rounded-lg bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 ring-1 ring-emerald-200"
                      >
                        {kw}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">
                      No direct job keyword matches detected.
                    </span>
                  )}
                </div>
              </div>

              {matchedSkillsDetailed.length > 0 && (
                <div className="mt-5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Matched Skill Evidence
                  </h3>
                  <div className="mt-2 space-y-2">
                    {matchedSkillsDetailed.map((ms) => (
                      <div
                        key={ms.skill}
                        className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-xs"
                      >
                        <span className="font-semibold text-navy-900">
                          {ms.skill}{" "}
                          <span className="text-[11px] font-normal text-slate-500">
                            ({ms.requirement_type})
                          </span>
                        </span>
                        <span
                          className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                            ms.demonstrated_in_experience
                              ? "bg-emerald-100 text-emerald-700"
                              : "bg-amber-100 text-amber-800"
                          }`}
                        >
                          {ms.demonstrated_in_experience
                            ? "Demonstrated in Experience/Projects"
                            : "Listed Only (Add Context)"}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="mt-4 flex flex-wrap gap-2">
              {(analysis.extracted_skills?.all_skills || []).length > 0 ? (
                analysis.extracted_skills.all_skills.map((skill) => {
                  const ev =
                    analysis.extracted_skills?.evidence_map?.[skill] || {};
                  const demo = ev.in_experience_or_projects;
                  return (
                    <span
                      key={skill}
                      title={
                        demo
                          ? "Backed by Experience or Projects"
                          : "Listed in skills section only"
                      }
                      className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold ring-1 ${
                        demo
                          ? "bg-emerald-50 text-emerald-700 ring-emerald-200"
                          : "bg-brand-50 text-brand-700 ring-brand-200"
                      }`}
                    >
                      {skill}
                    </span>
                  );
                })
              ) : (
                <span className="text-xs text-slate-500">
                  No cataloged skills detected.
                </span>
              )}
            </div>
          )}
        </div>

        {/* Missing Keywords & Missing Skills */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card">
          <h2 className="text-base font-bold text-navy-900">
            Missing Keywords &amp; Skill Gaps
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Terms present in the job description that were not detected in your
            resume
          </p>

          {analysis.has_job_description ? (
            <>
              <div className="mt-4">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Missing Keywords ({analysis.missing_keywords?.length || 0})
                </h3>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(analysis.missing_keywords || []).length > 0 ? (
                    analysis.missing_keywords.map((kw) => (
                      <span
                        key={kw}
                        className="inline-flex items-center rounded-lg bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-700 ring-1 ring-rose-200"
                      >
                        {kw}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs font-medium text-emerald-700">
                      Great coverage — no missing keywords detected!
                    </span>
                  )}
                </div>
              </div>

              {missingSkillsDetailed.length > 0 && (
                <div className="mt-5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Missing Job Skills by Priority
                  </h3>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {missingSkillsDetailed.map((ms) => (
                      <span
                        key={ms.skill}
                        className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-semibold ring-1 ${
                          ms.requirement_type === "required"
                            ? "bg-rose-50 text-rose-700 ring-rose-200"
                            : "bg-amber-50 text-amber-700 ring-amber-200"
                        }`}
                      >
                        {ms.skill}
                        <span className="text-[10px] uppercase opacity-75">
                          · {ms.requirement_type}
                        </span>
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="mt-6 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-6 text-center">
              <Target className="mx-auto h-7 w-7 text-slate-300" />
              <p className="mt-2 text-sm font-semibold text-slate-700">
                No Job Description Supplied
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Upload again with a target job description to identify missing
                job keywords and role-specific skill gaps.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Experience Indicators & Categorized JD Requirements */}
      <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-card">
        <h2 className="text-base font-bold text-navy-900">
          Experience, Semantic Similarity &amp; Job Requirement Indicators
        </h2>
        <p className="mt-0.5 text-xs text-slate-500">
          Objective signals extracted across your experience sections and job description
        </p>

        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Demonstrated Skills
            </p>
            <p className="mt-1 text-xl font-extrabold text-emerald-700">
              {expIndicators.demonstrated_skills_count ?? 0}
            </p>
            <p className="text-[11px] text-slate-500">Backed by experience/projects</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Listed-Only Skills
            </p>
            <p className="mt-1 text-xl font-extrabold text-amber-700">
              {expIndicators.listed_only_skills_count ?? 0}
            </p>
            <p className="text-[11px] text-slate-500">Unverified in bullet text</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Semantic Similarity
            </p>
            <p className="mt-1 text-xl font-extrabold text-brand-700">
              {expIndicators.semantic_similarity_pct !== null &&
              expIndicators.semantic_similarity_pct !== undefined
                ? `${expIndicators.semantic_similarity_pct}%`
                : "N/A"}
            </p>
            <p className="text-[11px] text-slate-500">TF-IDF cosine overlap</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Experience Mentioned
            </p>
            <p className="mt-1 text-xl font-extrabold text-navy-900">
              {expIndicators.years_mentioned !== null &&
              expIndicators.years_mentioned !== undefined
                ? `${expIndicators.years_mentioned}+ yrs`
                : "Not stated"}
            </p>
            <p className="text-[11px] text-slate-500">
              {expIndicators.required_years
                ? `JD requests ${expIndicators.required_years}+ yrs`
                : "No JD tenure specified"}
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Role Framing
            </p>
            <p className="mt-1 text-base font-extrabold text-navy-900">
              {expIndicators.role_title_alignment === true
                ? "Aligned"
                : expIndicators.role_title_alignment === false
                ? "Needs Tailoring"
                : "N/A"}
            </p>
            <p className="text-[11px] text-slate-500">Target title terminology</p>
          </div>
        </div>

        {expIndicators.jd_analysis?.skills_by_category &&
          Object.keys(expIndicators.jd_analysis.skills_by_category).length > 0 && (
            <div className="mt-5 border-t border-slate-100 pt-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Categorized Job Description Requirements
              </h3>
              <div className="mt-2.5 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
                {Object.entries(expIndicators.jd_analysis.skills_by_category).map(
                  ([category, skills]) => (
                    <div
                      key={category}
                      className="rounded-xl border border-slate-100 bg-slate-50/80 p-3"
                    >
                      <p className="text-xs font-bold text-navy-900">{category}</p>
                      <p className="mt-1 text-xs text-slate-600">
                        {skills.join(", ")}
                      </p>
                    </div>
                  )
                )}
              </div>
            </div>
          )}
      </div>

      {/* Strengths & Weaknesses */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-emerald-200/80 bg-white p-6 shadow-card">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-600" />
            <h2 className="text-base font-bold text-navy-900">
              Identified Strengths
            </h2>
          </div>
          <ul className="mt-4 space-y-2.5 text-sm text-slate-700">
            {(analysis.strengths || []).map((item, idx) => (
              <li key={idx} className="flex items-start gap-2.5">
                <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-emerald-500 shrink-0" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-2xl border border-amber-200/80 bg-white p-6 shadow-card">
          <div className="flex items-center gap-2">
            <ShieldAlert className="h-5 w-5 text-amber-600" />
            <h2 className="text-base font-bold text-navy-900">
              Areas for Improvement
            </h2>
          </div>
          <ul className="mt-4 space-y-2.5 text-sm text-slate-700">
            {(analysis.weaknesses || []).map((item, idx) => (
              <li key={idx} className="flex items-start gap-2.5">
                <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-amber-500 shrink-0" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Personalized Recommendations & Improvement Checklist */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-7">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-brand-600" />
            <h2 className="text-base font-bold text-navy-900">
              Personalized AI-Based Recommendations
            </h2>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Actionable guidance grounded strictly in extracted resume findings
          </p>

          <div className="mt-4 space-y-3.5">
            {(analysis.recommendations || []).map((rec, idx) => {
              const prioClass =
                PRIORITY_STYLES[rec.priority] || PRIORITY_STYLES.medium;
              return (
                <div
                  key={rec.id || idx}
                  className="rounded-xl border border-slate-200 bg-slate-50/70 p-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-bold text-navy-900">
                      {rec.title}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="rounded-md bg-slate-200/70 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                        {rec.category}
                      </span>
                      <span
                        className={`rounded-md border px-2 py-0.5 text-[11px] font-bold uppercase ${prioClass}`}
                      >
                        {rec.priority}
                      </span>
                    </div>
                  </div>
                  <p className="mt-2 text-xs text-slate-600 leading-relaxed">
                    {rec.description}
                  </p>
                  <p className="mt-2 rounded-lg bg-white px-3 py-2 text-xs font-medium text-navy-800 border border-slate-200/80">
                    <span className="font-bold text-brand-600">Action: </span>
                    {rec.action_item}
                  </p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Interactive Checklist */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-5">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-navy-900">
                Improvement Checklist
              </h2>
              <p className="text-xs text-slate-500">
                Track revisions as you refine your resume
              </p>
            </div>
            <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-bold text-brand-700">
              {completedCount} / {checklist.length}
            </span>
          </div>

          <div className="mt-4 space-y-2.5">
            {checklist.map((item, idx) => {
              const checked = !!checkedTasks[idx];
              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => toggleChecklistItem(idx)}
                  className={`flex w-full items-start gap-3 rounded-xl border p-3 text-left transition-all ${
                    checked
                      ? "border-emerald-200 bg-emerald-50/50 text-slate-500 line-through"
                      : "border-slate-200 bg-white hover:bg-slate-50 text-navy-900"
                  }`}
                >
                  {checked ? (
                    <CheckSquare className="h-4 w-4 shrink-0 text-emerald-600 mt-0.5" />
                  ) : (
                    <Square className="h-4 w-4 shrink-0 text-slate-400 mt-0.5" />
                  )}
                  <span className="text-xs font-medium leading-relaxed flex-1">
                    {item.task}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
