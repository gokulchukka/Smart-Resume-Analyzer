export function getScoreTier(score) {
  if (score === null || score === undefined) {
    return {
      label: "Not Evaluated",
      color: "#64748B",
      bg: "bg-slate-100",
      text: "text-slate-600",
      ring: "ring-slate-300",
    };
  }
  if (score >= 80) {
    return {
      label: "Strong Match",
      color: "#059669",
      bg: "bg-emerald-50",
      text: "text-emerald-700",
      ring: "ring-emerald-200",
    };
  }
  if (score >= 65) {
    return {
      label: "Good Readiness",
      color: "#2563EB",
      bg: "bg-brand-50",
      text: "text-brand-700",
      ring: "ring-brand-200",
    };
  }
  if (score >= 45) {
    return {
      label: "Moderate Fit",
      color: "#D97706",
      bg: "bg-amber-50",
      text: "text-amber-700",
      ring: "ring-amber-200",
    };
  }
  return {
    label: "Needs Improvement",
    color: "#DC2626",
    bg: "bg-rose-50",
    text: "text-rose-700",
    ring: "ring-rose-200",
  };
}

export default function ScoreRing({ score, size = 140, strokeWidth = 12, label = "Overall Score" }) {
  const numeric = typeof score === "number" ? Math.max(0, Math.min(100, score)) : 0;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (numeric / 100) * circumference;
  const tier = getScoreTier(score);

  return (
    <div className="flex flex-col items-center">
      <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#E2E8F0"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={tier.color}
            strokeWidth={strokeWidth}
            fill="transparent"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-3xl font-extrabold text-navy-900">
            {score !== null && score !== undefined ? Math.round(numeric) : "N/A"}
          </span>
          <span className="text-[11px] font-medium text-slate-500 uppercase tracking-wide">
            / 100
          </span>
        </div>
      </div>
      <span className="mt-2 text-xs font-semibold text-slate-500">{label}</span>
      <span
        className={`mt-1 inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${tier.bg} ${tier.text} ${tier.ring}`}
      >
        {tier.label}
      </span>
    </div>
  );
}
