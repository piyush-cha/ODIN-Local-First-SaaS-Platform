"use client";

export interface AgentProfile {
  id: string;
  name: string;
  subtitle: string;
  image: string;
  featured?: boolean;
  description: string;
}

export const ODIN_AGENTS: AgentProfile[] = [
  {
    id: "heimdall",
    name: "HEIMDALL",
    subtitle: "Monitor Events",
    image: "/images/agents/heimdall.png",
    description:
      "Maps incoming external events and operational updates to affected contract clauses and generates evidence-backed alerts.",
  },
  {
    id: "thor",
    name: "THOR",
    subtitle: "Extract & Analyze",
    image: "/images/agents/thor.png",
    description:
      "Extracts parties, clauses, payment terms, obligations, penalties, and dates with exact page & chunk citations.",
  },
  {
    id: "odin",
    name: "ODIN",
    subtitle: "Orchestrate & Synthesize",
    image: "/images/agents/odin.png",
    featured: true,
    description:
      "Central LangGraph orchestrator planning analysis stages, coordinating the council, and synthesizing the executive report.",
  },
  {
    id: "loki",
    name: "LOKI",
    subtitle: "Challenge & Find Risks",
    image: "/images/agents/loki.png",
    description:
      "Adversarial reviewer hunting hidden liabilities, auto-renewal traps, ambiguous language, and missing protections.",
  },
  {
    id: "norns",
    name: "NORNS",
    subtitle: "Timeline & Obligations",
    image: "/images/agents/norns.png",
    description:
      "Computes renewal notice cutoffs, deadlines, and worst-case exposure using deterministic date & math logic.",
  },
  {
    id: "tyr",
    name: "TYR",
    subtitle: "Arbitrate & Recommend",
    image: "/images/agents/tyr.png",
    description:
      "Arbitrates conflicting findings, scores risk (Critical-Low), and enforces human approval gates on high-impact actions.",
  },
];

export function AgentCouncil({
  variant = "compact",
  activeAgentId,
  onSelectAgent,
  completedAgents = [],
}: {
  variant?: "hero" | "compact";
  activeAgentId?: string | null;
  onSelectAgent?: (agent: AgentProfile) => void;
  completedAgents?: string[];
}) {
  const isHero = variant === "hero";

  return (
    <div className="mx-auto grid max-w-6xl grid-cols-2 items-end gap-3 sm:grid-cols-3 lg:grid-cols-6">
      {ODIN_AGENTS.map((agent) => {
        const isSelected = activeAgentId
          ? activeAgentId.toLowerCase() === agent.id
          : agent.featured;
        const isCompleted = completedAgents.some(
          (name) => name.toLowerCase() === agent.id
        );

        return (
          <button
            key={agent.id}
            type="button"
            onClick={() => onSelectAgent?.(agent)}
            className={`group relative flex flex-col items-center text-center transition-all duration-200 ${
              isSelected ? "-translate-y-1.5" : "hover:-translate-y-1"
            }`}
          >
            {/* Transparent PNG character standing freely with NO box */}
            <div
              className={`relative flex w-full items-end justify-center ${
                isHero ? "h-36 sm:h-44" : "h-28 sm:h-32"
              }`}
            >
              <img
                src={agent.image}
                alt={agent.name}
                className="max-h-full w-auto object-contain drop-shadow-[0_8px_18px_rgba(0,0,0,0.85)] transition-transform duration-200 group-hover:scale-105"
              />
              {isCompleted && (
                <span className="font-silk absolute right-2 top-1 border border-emerald-400 bg-emerald-950/90 px-1 py-0.5 text-[8px] text-emerald-300">
                  OK
                </span>
              )}
            </div>

            {/* Glowing Pixel Nameplate directly beneath the character */}
            <div
              className={`-mt-2 w-full px-2 py-2 ${
                isSelected
                  ? "pixel-panel-gold"
                  : "pixel-panel group-hover:border-[#f3c969]/70"
              }`}
            >
              <div
                className={`font-pixel text-xs font-bold tracking-wider sm:text-sm ${
                  isSelected ? "text-[#f3c969]" : "text-slate-100"
                }`}
              >
                {agent.name}
              </div>
              <div className="mt-0.5 text-[10px] text-slate-300">
                {agent.subtitle}
              </div>
            </div>
          </button>
        );
      })}
    </div>
  );
}
