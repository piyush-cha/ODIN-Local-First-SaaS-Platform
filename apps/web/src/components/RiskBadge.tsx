"use client";

const STYLES: Record<string, string> = {
  Critical: "bg-red-950/90 text-red-300 border-red-500",
  High: "bg-orange-950/90 text-orange-300 border-orange-400",
  Medium: "bg-amber-950/90 text-amber-300 border-amber-400",
  Low: "bg-emerald-950/90 text-emerald-300 border-emerald-400",
};

export function RiskBadge({ level }: { level: string | null | undefined }) {
  const label = (level || "Unanalyzed").toUpperCase();
  const style = STYLES[level || ""] ?? "bg-slate-900 text-slate-300 border-slate-600";
  return (
    <span
      className={`font-silk inline-flex items-center border-2 px-2 py-0.5 text-[10px] font-bold tracking-wider ${style}`}
    >
      {label}
    </span>
  );
}
