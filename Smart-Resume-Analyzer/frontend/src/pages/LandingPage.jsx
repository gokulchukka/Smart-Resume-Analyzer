import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart3,
  CheckCircle2,
  FileCheck2,
  FileDown,
  Layers,
  ShieldCheck,
  Sparkles,
  Target,
  UploadCloud,
} from "lucide-react";

const STEPS = [
  {
    step: "01",
    title: "Upload Resume & Role",
    desc: "Drop your PDF or DOCX resume and optionally paste a target job description and role title.",
    icon: UploadCloud,
  },
  {
    step: "02",
    title: "NLP Parsing & Section Audit",
    desc: "PyMuPDF and python-docx extract clean text while NLTK & rule pipelines audit 9 core resume sections.",
    icon: Layers,
  },
  {
    step: "03",
    title: "Proficiency-Aware Matching",
    desc: "Skills are normalized via synonym mapping and checked for real experience context vs. plain keyword lists.",
    icon: Target,
  },
  {
    step: "04",
    title: "Actionable Report & PDF",
    desc: "Review transparent weighted scores, missing keywords, an improvement checklist, and download a PDF report.",
    icon: FileDown,
  },
];

const FEATURES = [
  {
    title: "Real PDF & DOCX Extraction",
    desc: "Validates file signatures and extracts structured text from multi-page PDFs and Word tables.",
    icon: FileCheck2,
  },
  {
    title: "9-Section Structural Audit",
    desc: "Checks Contact Info, Summary, Education, Technical & Soft Skills, Experience, Projects, Certifications, and Achievements.",
    icon: Layers,
  },
  {
    title: "Transparent Weighted Scoring",
    desc: "Every point is explained clearly: Section Completeness (25%), Job Keywords (35%), Skills (25%), and Content Quality (15%).",
    icon: BarChart3,
  },
  {
    title: "Proficiency Over Keyword Stuffing",
    desc: "Distinguishes skills demonstrated inside Work Experience or Projects from skills merely listed in isolation.",
    icon: Award,
  },
  {
    title: "Honest AI-Based Recommendations",
    desc: "Surfaces genuine gaps, missing metrics, and weak phrasing without ever advising fabricated qualifications.",
    icon: Sparkles,
  },
  {
    title: "Privacy-First Architecture",
    desc: "Temporary uploads are purged immediately after parsing; raw resume text and personal contact details are never stored.",
    icon: ShieldCheck,
  },
];

export default function LandingPage() {
  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-navy-950 via-navy-900 to-brand-700 text-white">
        <div
          className="pointer-events-none absolute inset-0 opacity-20"
          style={{
            backgroundImage:
              "radial-gradient(circle at 20% 20%, #22D3EE 0%, transparent 45%), radial-gradient(circle at 80% 70%, #3B82F6 0%, transparent 50%)",
          }}
        />
        <div className="relative mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24 lg:px-8">
          <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
            <div className="lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-cyanaccent-400/30 bg-cyanaccent-500/10 px-3.5 py-1 text-xs font-semibold uppercase tracking-wider text-cyanaccent-400">
                <Sparkles className="h-3.5 w-3.5" />
                NLP-Powered Career Readiness Platform
              </div>
              <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
                Smart Resume Analyzer with{" "}
                <span className="bg-gradient-to-r from-cyanaccent-400 to-blue-300 bg-clip-text text-transparent">
                  Explainable AI Feedback
                </span>
              </h1>
              <p className="mt-5 max-w-2xl text-lg text-slate-300 leading-relaxed">
                Upload your PDF or DOCX resume, compare it against any target job
                description, uncover missing skills and keywords, and receive
                transparent, prioritized recommendations you can act on today.
              </p>

              <div className="mt-8 flex flex-wrap items-center gap-4">
                <Link
                  to="/upload"
                  className="inline-flex items-center gap-2 rounded-xl bg-cyanaccent-500 px-6 py-3.5 text-sm font-bold text-navy-950 shadow-lg transition-all hover:bg-cyanaccent-400 focus:outline-none focus:ring-2 focus:ring-cyanaccent-400"
                >
                  Analyze Your Resume
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/dashboard"
                  className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-6 py-3.5 text-sm font-semibold text-white backdrop-blur-sm transition-all hover:bg-white/20"
                >
                  Open Dashboard
                </Link>
              </div>

              <div className="mt-8 flex flex-wrap items-center gap-6 text-sm text-slate-300">
                <span className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-cyanaccent-400" />
                  PDF &amp; DOCX Support
                </span>
                <span className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-cyanaccent-400" />
                  Transparent 0–100 Scoring
                </span>
                <span className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-cyanaccent-400" />
                  Instant PDF Export
                </span>
              </div>
            </div>

            {/* SaaS UI Preview Card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-white/15 bg-white/10 p-6 shadow-2xl backdrop-blur-md">
                <div className="flex items-center justify-between border-b border-white/10 pb-4">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-cyanaccent-400">
                      Sample Compatibility Report
                    </p>
                    <p className="mt-1 text-base font-bold text-white">
                      Full-Stack Software Engineer
                    </p>
                  </div>
                  <div className="flex h-14 w-14 flex-col items-center justify-center rounded-2xl bg-emerald-500/20 border border-emerald-400/40">
                    <span className="text-xl font-extrabold text-emerald-300">
                      84
                    </span>
                    <span className="text-[10px] text-emerald-200">/ 100</span>
                  </div>
                </div>

                <div className="mt-5 space-y-3.5">
                  {[
                    { label: "Section Completeness (25%)", value: "89%" },
                    { label: "Job Keyword Alignment (35%)", value: "81%" },
                    { label: "Skills Alignment (25%)", value: "86%" },
                    { label: "Content Quality (15%)", value: "80%" },
                  ].map((item) => (
                    <div key={item.label}>
                      <div className="flex justify-between text-xs font-medium text-slate-200">
                        <span>{item.label}</span>
                        <span className="font-bold text-cyanaccent-400">
                          {item.value}
                        </span>
                      </div>
                      <div className="mt-1.5 h-2 rounded-full bg-white/10 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-brand-500 to-cyanaccent-400"
                          style={{ width: item.value }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-5 rounded-xl bg-navy-950/60 p-3.5 border border-white/10 text-xs text-slate-300">
                  <span className="font-semibold text-white">AI Insight:</span>{" "}
                  Docker &amp; Python are evidenced in Work Experience; add
                  project context for Redis to strengthen backend alignment.
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto">
          <span className="text-xs font-bold uppercase tracking-wider text-brand-600">
            Workflow
          </span>
          <h2 className="mt-2 text-3xl font-extrabold text-navy-900 sm:text-4xl">
            How ResumeIQ Analyzes Your Resume
          </h2>
          <p className="mt-3 text-slate-600">
            From raw document extraction to explainable career insights in four
            transparent stages.
          </p>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map(({ step, title, desc, icon: Icon }) => (
            <div
              key={step}
              className="relative rounded-2xl border border-slate-200 bg-white p-6 shadow-card transition-all hover:-translate-y-0.5 hover:shadow-elevated"
            >
              <div className="flex items-center justify-between">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand-50 text-brand-600">
                  <Icon className="h-5 w-5" />
                </div>
                <span className="text-sm font-extrabold text-slate-300">
                  {step}
                </span>
              </div>
              <h3 className="mt-4 text-base font-bold text-navy-900">{title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                {desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Key Features */}
      <section className="border-y border-slate-200 bg-white py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <span className="text-xs font-bold uppercase tracking-wider text-cyanaccent-600">
              Capabilities
            </span>
            <h2 className="mt-2 text-3xl font-extrabold text-navy-900 sm:text-4xl">
              Built for Accuracy, Transparency, and Action
            </h2>
            <p className="mt-3 text-slate-600">
              No black-box guesses or mock scores. Every metric is computed
              directly from your uploaded document.
            </p>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map(({ title, desc, icon: Icon }) => (
              <div
                key={title}
                className="rounded-2xl border border-slate-200/80 bg-slate-50/70 p-6 transition-all hover:bg-white hover:shadow-card"
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-navy-900 text-cyanaccent-400">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-base font-bold text-navy-900">
                  {title}
                </h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                  {desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="mx-auto w-full max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-gradient-to-r from-navy-900 via-brand-700 to-cyanaccent-600 px-6 py-12 text-center text-white shadow-elevated sm:px-12">
          <h2 className="text-2xl font-extrabold sm:text-3xl">
            Ready to Benchmark Your Resume?
          </h2>
          <p className="mx-auto mt-3 max-w-xl text-sm sm:text-base text-blue-100">
            Upload your resume in PDF or DOCX format to receive a full section
            audit, skill alignment breakdown, and downloadable PDF report.
          </p>
          <div className="mt-7 flex flex-wrap justify-center gap-4">
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 text-sm font-bold text-navy-900 shadow-sm hover:bg-slate-100 transition-colors"
            >
              Start Resume Analysis
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/about"
              className="inline-flex items-center gap-2 rounded-xl border border-white/30 px-6 py-3 text-sm font-semibold text-white hover:bg-white/10 transition-colors"
            >
              Learn How Scoring Works
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
