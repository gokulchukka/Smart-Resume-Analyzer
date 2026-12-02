import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertCircle,
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  FileText,
  Info,
  Loader2,
  SlidersHorizontal,
  Sparkles,
  Trash2,
  UploadCloud,
} from "lucide-react";
import { analyzeResume, extractErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

const MAX_MB = 5;
const MAX_BYTES = MAX_MB * 1024 * 1024;

const SAMPLE_JD = `We are seeking a Full-Stack Software Engineer to design and scale cloud web applications.

Required Qualifications:
- 2+ years of experience building REST APIs with Python (Flask or Django) and SQL databases (PostgreSQL or SQLite).
- Strong frontend development skills using React, JavaScript/TypeScript, and Tailwind CSS.
- Experience with Git version control, unit/integration testing (Pytest or Jest), and Docker.
- Strong communication, teamwork, and analytical problem-solving skills.

Preferred / Nice to Have:
- Experience with CI/CD pipelines, AWS or Azure cloud deployments, and Redis caching.`;

const DEFAULT_WEIGHTS = {
  section: 25,
  keyword: 35,
  skills: 25,
  quality: 15,
};

export default function UploadPage() {
  const navigate = useNavigate();
  const { addToast } = useToast();
  const fileInputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [targetRole, setTargetRole] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [showWeights, setShowWeights] = useState(false);
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS);
  const [validationError, setValidationError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const validateFile = (candidate) => {
    if (!candidate) return false;
    const name = candidate.name.toLowerCase();
    if (!name.endsWith(".pdf") && !name.endsWith(".docx")) {
      setValidationError(
        "Unsupported file format. Please upload a .pdf or .docx resume."
      );
      return false;
    }
    if (candidate.size === 0) {
      setValidationError("The selected file is empty (0 bytes).");
      return false;
    }
    if (candidate.size > MAX_BYTES) {
      setValidationError(
        `File exceeds the ${MAX_MB} MB upload limit (${(
          candidate.size /
          (1024 * 1024)
        ).toFixed(2)} MB).`
      );
      return false;
    }
    setValidationError("");
    return true;
  };

  const handleFilePick = (selected) => {
    if (validateFile(selected)) {
      setFile(selected);
    } else {
      setFile(null);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFilePick(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setValidationError("Please select a PDF or DOCX resume before analyzing.");
      return;
    }

    const weightSum =
      Number(weights.section) +
      Number(weights.keyword) +
      Number(weights.skills) +
      Number(weights.quality);
    if (weightSum <= 0) {
      setValidationError("Scoring weights must sum to a positive number.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("target_job_role", targetRole.trim());
    formData.append("job_description", jobDescription.trim());
    formData.append("weight_section_completeness", String(weights.section));
    formData.append("weight_keyword_alignment", String(weights.keyword));
    formData.append("weight_skills_alignment", String(weights.skills));
    formData.append("weight_content_quality", String(weights.quality));

    setSubmitting(true);
    setUploadProgress(0);
    setValidationError("");

    try {
      const analysis = await analyzeResume(formData, (pct) => {
        setUploadProgress(pct);
      });
      addToast("Resume analyzed successfully!", "success");
      navigate(`/analyses/${analysis.id}`);
    } catch (err) {
      const msg = extractErrorMessage(
        err,
        "Unable to analyze the uploaded resume."
      );
      setValidationError(msg);
      addToast(msg, "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8 fade-in-up">
      <div className="mb-8">
        <span className="text-xs font-bold uppercase tracking-wider text-brand-600">
          Resume Evaluation
        </span>
        <h1 className="mt-1 text-3xl font-extrabold text-navy-900">
          Upload &amp; Analyze Resume
        </h1>
        <p className="mt-2 text-sm text-slate-600">
          Upload your PDF or DOCX resume. Add a target job description to
          measure keyword alignment and skill gaps, or run a standalone
          resume quality audit.
        </p>
      </div>

      <form
        onSubmit={handleSubmit}
        className="space-y-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-card sm:p-8"
      >
        {/* Drag & Drop Upload Zone */}
        <div>
          <label className="block text-sm font-bold text-navy-900 mb-2">
            Resume Document <span className="text-rose-500">*</span>
          </label>
          <div
            onDragEnter={(e) => {
              e.preventDefault();
              setDragActive(true);
            }}
            onDragOver={(e) => {
              e.preventDefault();
              setDragActive(true);
            }}
            onDragLeave={(e) => {
              e.preventDefault();
              setDragActive(false);
            }}
            onDrop={handleDrop}
            onClick={() => !submitting && fileInputRef.current?.click()}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if ((e.key === "Enter" || e.key === " ") && !submitting) {
                fileInputRef.current?.click();
              }
            }}
            className={`cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition-all ${
              dragActive
                ? "border-brand-600 bg-brand-50/70"
                : file
                ? "border-emerald-300 bg-emerald-50/40"
                : "border-slate-300 bg-slate-50/70 hover:border-brand-500 hover:bg-brand-50/30"
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              className="hidden"
              onChange={(e) => {
                if (e.target.files?.[0]) {
                  handleFilePick(e.target.files[0]);
                }
              }}
            />

            {file ? (
              <div className="flex flex-col items-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-100 text-emerald-700">
                  <FileText className="h-6 w-6" />
                </div>
                <p className="mt-3 text-sm font-bold text-navy-900">
                  {file.name}
                </p>
                <p className="mt-0.5 text-xs text-slate-500">
                  {(file.size / 1024).toFixed(1)} KB · Ready for parsing
                </p>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    setFile(null);
                    if (fileInputRef.current) fileInputRef.current.value = "";
                  }}
                  className="mt-3 inline-flex items-center gap-1.5 rounded-lg border border-rose-200 bg-white px-3 py-1.5 text-xs font-semibold text-rose-600 hover:bg-rose-50"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Remove file
                </button>
              </div>
            ) : (
              <div className="flex flex-col items-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-100 text-brand-600">
                  <UploadCloud className="h-6 w-6" />
                </div>
                <p className="mt-3 text-sm font-semibold text-navy-900">
                  Drag and drop your resume here, or{" "}
                  <span className="text-brand-600 underline">browse files</span>
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Supports PDF and DOCX up to {MAX_MB} MB
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Target Job Role */}
        <div>
          <label
            htmlFor="target-job-role"
            className="block text-sm font-bold text-navy-900"
          >
            Target Job Title <span className="text-slate-400 font-normal">(Optional)</span>
          </label>
          <div className="relative mt-2">
            <Briefcase className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              id="target-job-role"
              type="text"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              maxLength={200}
              placeholder="e.g., Full-Stack Software Engineer, Data Analyst"
              className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pl-10 pr-4 text-sm text-navy-900 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
            />
          </div>
        </div>

        {/* Job Description */}
        <div>
          <div className="flex items-center justify-between gap-2">
            <label
              htmlFor="job-description"
              className="block text-sm font-bold text-navy-900"
            >
              Job Description{" "}
              <span className="text-slate-400 font-normal">(Optional — enables Job Match scoring)</span>
            </label>
            <button
              type="button"
              onClick={() => {
                if (!targetRole.trim()) {
                  setTargetRole("Full-Stack Software Engineer");
                }
                setJobDescription(SAMPLE_JD);
              }}
              className="text-xs font-semibold text-brand-600 hover:text-brand-700"
            >
              Insert sample JD
            </button>
          </div>
          <textarea
            id="job-description"
            rows={7}
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Paste the job requirements, responsibilities, and desired skills here..."
            className="mt-2 w-full rounded-xl border border-slate-200 bg-white p-3.5 text-sm text-navy-900 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
          />
        </div>

        {/* Transparent Scoring Note & Configurable Weights */}
        <div className="rounded-xl border border-blue-100 bg-brand-50/60 p-4 text-xs text-slate-700">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-start gap-3">
              <Info className="h-4 w-4 shrink-0 text-brand-600 mt-0.5" />
              <div>
                <p className="font-semibold text-navy-900">
                  How your score is computed
                </p>
                <p className="mt-0.5 leading-relaxed">
                  {(() => {
                    const total =
                      Number(weights.section) +
                      Number(weights.keyword) +
                      Number(weights.skills) +
                      Number(weights.quality);
                    const norm = (val) =>
                      total > 0 ? Math.round((Number(val) / total) * 1000) / 10 : 0;
                    return (
                      <>
                        With a Job Description: Section Completeness ({norm(weights.section)}%) + Job Keyword
                        Alignment ({norm(weights.keyword)}%) + Skills Alignment ({norm(weights.skills)}%) + Content Quality ({norm(weights.quality)}%).
                        Without a Job Description, job-match metrics are omitted and
                        readiness is scored from Section Completeness and Content Quality.
                      </>
                    );
                  })()}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setShowWeights((s) => !s)}
              className="inline-flex shrink-0 items-center gap-1 rounded-lg border border-brand-200 bg-white px-2.5 py-1.5 text-[11px] font-semibold text-brand-700 hover:bg-brand-50"
            >
              <SlidersHorizontal className="h-3.5 w-3.5" />
              Weights
              {showWeights ? (
                <ChevronUp className="h-3.5 w-3.5" />
              ) : (
                <ChevronDown className="h-3.5 w-3.5" />
              )}
            </button>
          </div>

          {showWeights && (
            <div className="mt-4 border-t border-blue-100 pt-3">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-navy-900">
                  Customize Scoring Weights (normalized automatically to 100%)
                </span>
                <button
                  type="button"
                  onClick={() => setWeights(DEFAULT_WEIGHTS)}
                  className="text-[11px] font-semibold text-brand-600 hover:underline"
                >
                  Reset defaults (25 / 35 / 25 / 15)
                </button>
              </div>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                {[
                  { key: "section", label: "Sections %" },
                  { key: "keyword", label: "Keywords %" },
                  { key: "skills", label: "Skills %" },
                  { key: "quality", label: "Quality %" },
                ].map((item) => (
                  <label key={item.key} className="block">
                    <span className="text-[11px] font-medium text-slate-600">
                      {item.label}
                    </span>
                    <input
                      type="number"
                      min={0}
                      max={100}
                      value={weights[item.key]}
                      onChange={(e) =>
                        setWeights((prev) => ({
                          ...prev,
                          [item.key]: Math.max(0, Math.min(100, Number(e.target.value) || 0)),
                        }))
                      }
                      className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-navy-900 focus:border-brand-500 focus:outline-none"
                    />
                  </label>
                ))}
              </div>
            </div>
          )}
        </div>

        {validationError && (
          <div
            role="alert"
            className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
          >
            <AlertCircle className="h-5 w-5 shrink-0 mt-0.5" />
            <span>{validationError}</span>
          </div>
        )}

        {/* Progress Indicator */}
        {submitting && (
          <div className="rounded-xl border border-brand-200 bg-brand-50/50 p-4">
            <div className="flex items-center justify-between text-xs font-semibold text-brand-700">
              <span className="flex items-center gap-2">
                <Loader2 className="h-4 w-4 animate-spin" />
                {uploadProgress < 100
                  ? "Uploading document..."
                  : "Extracting text, detecting sections & running NLP matching..."}
              </span>
              <span>{uploadProgress}%</span>
            </div>
            <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-brand-100">
              <div
                className="h-full rounded-full bg-brand-600 transition-all duration-300"
                style={{ width: `${Math.max(12, uploadProgress)}%` }}
              />
            </div>
          </div>
        )}

        <div className="flex items-center justify-end gap-3 pt-2">
          <button
            type="submit"
            disabled={submitting}
            className="inline-flex items-center gap-2 rounded-xl bg-brand-600 px-6 py-3 text-sm font-bold text-white shadow-sm transition-all hover:bg-brand-700 focus:outline-none focus:ring-2 focus:ring-brand-500 focus:ring-offset-2 disabled:opacity-60"
          >
            {submitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Analyzing Resume...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Analyze Resume
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
