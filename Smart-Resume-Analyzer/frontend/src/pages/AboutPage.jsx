import {
  CheckCircle2,
  Cpu,
  Database,
  FileCode2,
  Lock,
  Scale,
  Server,
} from "lucide-react";

const OBJECTIVES = [
  "Automate accurate text extraction from PDF and DOCX resumes without manual copy-pasting.",
  "Audit structural completeness across 9 standard resume sections.",
  "Extract and normalize technical and soft skills using synonym mapping.",
  "Compare resume evidence against target job descriptions without confusing keyword listing with true proficiency.",
  "Provide transparent, reproducible scoring and honest, actionable improvement recommendations.",
];

const STACK = [
  {
    group: "Frontend",
    icon: FileCode2,
    items: [
      "React.js 19 & Vite",
      "Tailwind CSS",
      "Recharts Data Visualization",
      "Lucide Icons & React Router",
    ],
  },
  {
    group: "Backend & REST API",
    icon: Server,
    items: [
      "Python 3 & Flask 3.1",
      "Flask-CORS & Werkzeug Security",
      "ReportLab PDF Generator",
      "Environment-Based Config",
    ],
  },
  {
    group: "NLP & Parsing",
    icon: Cpu,
    items: [
      "PyMuPDF (fitz) for PDF",
      "python-docx for DOCX",
      "NLTK Tokenization & Lemmatization",
      "Synonym Catalog & Rule Engine",
    ],
  },
  {
    group: "Database & Testing",
    icon: Database,
    items: [
      "SQLite Relational Storage",
      "SQLAlchemy ORM Models",
      "Cascade Foreign-Key Relations",
      "Pytest Automated Suite",
    ],
  },
];

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8 fade-in-up">
      <div className="rounded-3xl bg-gradient-to-br from-navy-950 via-navy-900 to-brand-700 p-8 text-white shadow-elevated sm:p-10">
        <span className="text-xs font-bold uppercase tracking-wider text-cyanaccent-400">
          Project Overview
        </span>
        <h1 className="mt-2 text-3xl font-extrabold sm:text-4xl">
          Smart Resume Analyzer with AI-Based Feedback
        </h1>
        <p className="mt-4 max-w-3xl text-sm sm:text-base text-slate-300 leading-relaxed">
          ResumeIQ is a full-stack intelligent career analytics platform built
          to evaluate resume quality, measure job-description compatibility, and
          generate explainable feedback reports using real document parsing and
          NLP pipelines.
        </p>
      </div>

      {/* Objectives */}
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-7">
          <h2 className="text-lg font-bold text-navy-900">
            Project Objectives
          </h2>
          <ul className="mt-4 space-y-3 text-sm text-slate-700">
            {OBJECTIVES.map((obj, idx) => (
              <li key={idx} className="flex items-start gap-2.5">
                <CheckCircle2 className="h-5 w-5 shrink-0 text-brand-600 mt-0.5" />
                <span>{obj}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Scoring Methodology */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-card lg:col-span-5">
          <div className="flex items-center gap-2">
            <Scale className="h-5 w-5 text-cyanaccent-600" />
            <h2 className="text-lg font-bold text-navy-900">
              Transparent Scoring Weights
            </h2>
          </div>
          <p className="mt-2 text-xs text-slate-500">
            Configurable via environment variables; default job-comparison model:
          </p>
          <div className="mt-4 space-y-3 text-sm">
            {[
              { name: "Section Completeness", weight: "25%" },
              { name: "Job Keyword Alignment", weight: "35%" },
              { name: "Skills Alignment (Evidence-Weighted)", weight: "25%" },
              { name: "Content Quality Indicators", weight: "15%" },
            ].map((row) => (
              <div
                key={row.name}
                className="flex items-center justify-between rounded-xl bg-slate-50 px-3.5 py-2.5 border border-slate-100"
              >
                <span className="font-medium text-navy-900">{row.name}</span>
                <span className="font-extrabold text-brand-600">
                  {row.weight}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* System Features */}
      <div className="mt-8">
        <h2 className="text-xl font-extrabold text-navy-900">
          System Features
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[
            {
              title: "Document Validation & Parsing",
              desc: "Validates PDF/DOCX magic bytes, size limits, and extracts normalized text from paragraphs and layout tables.",
            },
            {
              title: "9-Section Structural Detection",
              desc: "Detects Contact Info, Summary, Education, Technical Skills, Soft Skills, Experience, Projects, Certifications, and Achievements.",
            },
            {
              title: "Synonym & Evidence-Aware Skills",
              desc: "Normalizes aliases (e.g., js, k8s, postgres) and verifies whether skills are demonstrated in Experience/Projects.",
            },
            {
              title: "JD Analysis & Semantic Matching",
              desc: "Categorizes required vs. preferred job skills, extracts salient n-grams, and computes TF-IDF cosine similarity.",
            },
            {
              title: "Configurable Scoring & AI Feedback",
              desc: "Supports custom component weights, omits job-match metrics when no JD is supplied, and produces honest action plans.",
            },
            {
              title: "SQLite History & PDF Export",
              desc: "Persists structured analysis history with relational recommendations and generates downloadable ReportLab PDFs.",
            },
          ].map((feat) => (
            <div
              key={feat.title}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card"
            >
              <h3 className="text-sm font-bold text-navy-900">{feat.title}</h3>
              <p className="mt-1.5 text-xs text-slate-600 leading-relaxed">
                {feat.desc}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Technology Stack */}
      <div className="mt-8">
        <h2 className="text-xl font-extrabold text-navy-900">
          Technology Stack
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {STACK.map(({ group, icon: Icon, items }) => (
            <div
              key={group}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card"
            >
              <div className="flex items-center gap-2.5">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-50 text-brand-600">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-sm font-bold text-navy-900">{group}</h3>
              </div>
              <ul className="mt-4 space-y-1.5 text-xs text-slate-600">
                {items.map((it) => (
                  <li key={it}>• {it}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>

      {/* Security & Privacy */}
      <div className="mt-8 rounded-2xl border border-slate-200 bg-slate-900 p-6 text-slate-200 shadow-card">
        <div className="flex items-start gap-3">
          <Lock className="h-5 w-5 shrink-0 text-cyanaccent-400 mt-0.5" />
          <div>
            <h2 className="text-base font-bold text-white">
              Security &amp; Data Privacy Design
            </h2>
            <p className="mt-1.5 text-xs text-slate-300 leading-relaxed">
              Server-side validation verifies both file extensions and actual
              binary magic bytes (%PDF- and DOCX ZIP structures), enforces
              configurable file size limits, sanitizes filenames against path
              traversal, processes uploads inside auto-purged temporary
              directories, and stores only analytical findings—never raw resume
              text or personal email/phone details.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
