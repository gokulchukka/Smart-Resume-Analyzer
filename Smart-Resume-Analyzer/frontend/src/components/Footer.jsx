import { Link } from "react-router-dom";
import { FileSearch, ShieldCheck } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-navy-950 text-slate-300">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
          <div>
            <div className="flex items-center gap-2 text-white font-bold">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600">
                <FileSearch className="h-4 w-4" />
              </div>
              <span className="text-lg">ResumeIQ</span>
            </div>
            <p className="mt-3 text-sm text-slate-400 leading-relaxed">
              Intelligent resume parsing, transparent job-description matching,
              and actionable NLP-based career feedback.
            </p>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Platform
            </h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <Link to="/dashboard" className="hover:text-cyanaccent-400 transition-colors">
                  Analytics Dashboard
                </Link>
              </li>
              <li>
                <Link to="/upload" className="hover:text-cyanaccent-400 transition-colors">
                  Analyze Resume
                </Link>
              </li>
              <li>
                <Link to="/history" className="hover:text-cyanaccent-400 transition-colors">
                  Analysis History
                </Link>
              </li>
              <li>
                <Link to="/about" className="hover:text-cyanaccent-400 transition-colors">
                  Architecture &amp; Methodology
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Privacy &amp; Transparency
            </h3>
            <div className="mt-3 flex items-start gap-2.5 text-sm text-slate-400">
              <ShieldCheck className="h-5 w-5 text-cyanaccent-400 shrink-0 mt-0.5" />
              <p>
                Uploaded files are parsed in temporary storage and deleted
                immediately after analysis. Scores follow documented,
                explainable formulas.
              </p>
            </div>
          </div>
        </div>

        <div className="mt-8 border-t border-slate-800 pt-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500">
          <p>Smart Resume Analyzer with AI-Based Feedback — Major Project</p>
          <p>React · Vite · Tailwind CSS · Flask · PyMuPDF · NLTK · SQLite</p>
        </div>
      </div>
    </footer>
  );
}
