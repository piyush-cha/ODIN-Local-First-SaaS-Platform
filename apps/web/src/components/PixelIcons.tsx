"use client";

/* Crisp 16x16 / 24x24 pixel-art SVG icons using shapeRendering="crispEdges" */

export function PixelValknutIcon({ className = "h-7 w-7" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="7" y="1" width="2" height="2" fill="#f3c969" />
      <rect x="5" y="3" width="2" height="2" fill="#f3c969" />
      <rect x="9" y="3" width="2" height="2" fill="#f3c969" />
      <rect x="3" y="5" width="2" height="4" fill="#f3c969" />
      <rect x="11" y="5" width="2" height="4" fill="#f3c969" />
      <rect x="7" y="5" width="2" height="6" fill="#ffd97d" />
      <rect x="5" y="9" width="2" height="2" fill="#f3c969" />
      <rect x="9" y="9" width="2" height="2" fill="#f3c969" />
      <rect x="3" y="11" width="10" height="2" fill="#f3c969" />
      <rect x="7" y="13" width="2" height="2" fill="#b48528" />
    </svg>
  );
}

export function PixelScrollIcon({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="3" y="2" width="9" height="12" fill="#e6cfa0" />
      <rect x="2" y="2" width="1" height="10" fill="#b08b4f" />
      <rect x="12" y="4" width="2" height="10" fill="#c7a467" />
      <rect x="4" y="4" width="6" height="1" fill="#593f1f" />
      <rect x="4" y="6" width="6" height="1" fill="#593f1f" />
      <rect x="4" y="8" width="4" height="1" fill="#593f1f" />
      <rect x="9" y="10" width="3" height="3" fill="#c93b3b" />
      <rect x="10" y="11" width="1" height="1" fill="#f3c969" />
    </svg>
  );
}

export function PixelCalendarIcon({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="2" y="3" width="12" height="11" fill="#e2e8f0" />
      <rect x="2" y="3" width="12" height="3" fill="#c93b3b" />
      <rect x="4" y="1" width="2" height="3" fill="#94a3b8" />
      <rect x="10" y="1" width="2" height="3" fill="#94a3b8" />
      <rect x="4" y="8" width="2" height="2" fill="#334155" />
      <rect x="7" y="8" width="2" height="2" fill="#334155" />
      <rect x="10" y="8" width="2" height="2" fill="#f3c969" />
      <rect x="4" y="11" width="2" height="2" fill="#334155" />
      <rect x="7" y="11" width="2" height="2" fill="#ef4444" />
    </svg>
  );
}

export function PixelAlertIcon({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="7" y="2" width="2" height="2" fill="#ef4444" />
      <rect x="6" y="4" width="4" height="2" fill="#ef4444" />
      <rect x="5" y="6" width="6" height="2" fill="#dc2626" />
      <rect x="4" y="8" width="8" height="2" fill="#dc2626" />
      <rect x="3" y="10" width="10" height="2" fill="#b91c1c" />
      <rect x="2" y="12" width="12" height="2" fill="#991b1b" />
      <rect x="7" y="5" width="2" height="5" fill="#fef08a" />
      <rect x="7" y="11" width="2" height="2" fill="#fef08a" />
    </svg>
  );
}

export function PixelQuillIcon({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="2" y="4" width="8" height="10" fill="#e6cfa0" />
      <rect x="4" y="6" width="4" height="1" fill="#593f1f" />
      <rect x="4" y="8" width="4" height="1" fill="#593f1f" />
      <rect x="4" y="10" width="3" height="1" fill="#593f1f" />
      <rect x="12" y="2" width="2" height="3" fill="#f8fafc" />
      <rect x="11" y="4" width="2" height="3" fill="#e2e8f0" />
      <rect x="10" y="7" width="2" height="2" fill="#cbd5e1" />
      <rect x="9" y="9" width="2" height="2" fill="#f3c969" />
    </svg>
  );
}

export function PixelUploadIcon({ className = "h-5 w-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" shapeRendering="crispEdges" className={className} fill="none">
      <rect x="3" y="2" width="7" height="12" fill="#e2e8f0" />
      <rect x="10" y="4" width="3" height="10" fill="#cbd5e1" />
      <rect x="7" y="6" width="2" height="5" fill="#0f172a" />
      <rect x="6" y="7" width="4" height="1" fill="#0f172a" />
      <rect x="5" y="12" width="6" height="1" fill="#0f172a" />
    </svg>
  );
}

export function PixelAgentEmblem({
  agentId,
  className = "h-10 w-10",
}: {
  agentId: string;
  className?: string;
}) {
  const id = agentId.toLowerCase();

  // HEIMDALL: Golden winged helm, blonde beard, blue-gold armor, spyglass
  if (id === "heimdall") {
    return (
      <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
        {/* Wings */}
        <rect x="3" y="4" width="3" height="5" fill="#e2e8f0" />
        <rect x="18" y="4" width="3" height="5" fill="#e2e8f0" />
        {/* Golden Helm */}
        <rect x="7" y="3" width="10" height="5" fill="#f3c969" />
        <rect x="6" y="6" width="12" height="3" fill="#d97706" />
        {/* Face & Blonde Beard */}
        <rect x="8" y="9" width="8" height="4" fill="#fcd5b5" />
        <rect x="9" y="10" width="2" height="1" fill="#1e293b" />
        <rect x="13" y="10" width="2" height="1" fill="#1e293b" />
        <rect x="8" y="13" width="8" height="4" fill="#fbbf24" />
        {/* Blue/Gold Armor & Spyglass */}
        <rect x="5" y="17" width="14" height="6" fill="#1e3a8a" />
        <rect x="7" y="17" width="10" height="2" fill="#f3c969" />
        <rect x="14" y="11" width="7" height="2" fill="#f3c969" />
      </svg>
    );
  }

  // THOR: Red hair & beard, winged steel helm, crimson cape, glowing Mjolnir
  if (id === "thor") {
    return (
      <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
        {/* Wings & Steel Helm */}
        <rect x="4" y="4" width="3" height="4" fill="#f8fafc" />
        <rect x="17" y="4" width="3" height="4" fill="#f8fafc" />
        <rect x="7" y="4" width="10" height="4" fill="#94a3b8" />
        {/* Face & Red Beard */}
        <rect x="8" y="8" width="8" height="4" fill="#fcd5b5" />
        <rect x="9" y="9" width="2" height="1" fill="#38bdf8" />
        <rect x="13" y="9" width="2" height="1" fill="#38bdf8" />
        <rect x="7" y="12" width="10" height="5" fill="#b45309" />
        <rect x="8" y="13" width="8" height="3" fill="#c2410c" />
        {/* Crimson Cape & Armor */}
        <rect x="4" y="17" width="16" height="6" fill="#991b1b" />
        <rect x="7" y="17" width="10" height="6" fill="#334155" />
        {/* Mjolnir */}
        <rect x="17" y="10" width="5" height="4" fill="#38bdf8" />
        <rect x="19" y="14" width="1" height="5" fill="#78350f" />
      </svg>
    );
  }

  // ODIN: Golden crown, eyepatch, long white beard, crimson/blue cloak, two ravens
  if (id === "odin") {
    return (
      <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
        {/* Ravens */}
        <rect x="2" y="11" width="3" height="4" fill="#0f172a" />
        <rect x="1" y="12" width="1" height="1" fill="#f3c969" />
        <rect x="19" y="11" width="3" height="4" fill="#0f172a" />
        <rect x="22" y="12" width="1" height="1" fill="#f3c969" />
        {/* Crown */}
        <rect x="7" y="2" width="2" height="3" fill="#f3c969" />
        <rect x="11" y="1" width="2" height="4" fill="#ffd97d" />
        <rect x="15" y="2" width="2" height="3" fill="#f3c969" />
        <rect x="7" y="5" width="10" height="2" fill="#d97706" />
        {/* Face + Eyepatch */}
        <rect x="8" y="7" width="8" height="4" fill="#fcd5b5" />
        <rect x="9" y="8" width="2" height="2" fill="#0f172a" />
        <rect x="13" y="8" width="2" height="1" fill="#38bdf8" />
        {/* Long White Beard */}
        <rect x="7" y="11" width="10" height="6" fill="#f1f5f9" />
        <rect x="9" y="17" width="6" height="2" fill="#cbd5e1" />
        {/* Royal Cloak */}
        <rect x="4" y="16" width="16" height="7" fill="#1e3a8a" />
        <rect x="6" y="16" width="12" height="2" fill="#991b1b" />
        <rect x="10" y="18" width="4" height="5" fill="#f3c969" />
      </svg>
    );
  }

  // LOKI: Curved golden horns, dark hair, emerald cloak & green magic
  if (id === "loki") {
    return (
      <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
        {/* Golden Horns */}
        <rect x="6" y="1" width="2" height="5" fill="#f3c969" />
        <rect x="16" y="1" width="2" height="5" fill="#f3c969" />
        <rect x="8" y="5" width="8" height="2" fill="#d97706" />
        {/* Dark Hair & Face */}
        <rect x="7" y="7" width="10" height="3" fill="#0f172a" />
        <rect x="8" y="9" width="8" height="5" fill="#fcd5b5" />
        <rect x="9" y="11" width="2" height="1" fill="#10b981" />
        <rect x="13" y="11" width="2" height="1" fill="#10b981" />
        {/* Emerald Cloak & Magic */}
        <rect x="5" y="15" width="14" height="8" fill="#15803d" />
        <rect x="8" y="15" width="8" height="8" fill="#064e3b" />
        <rect x="18" y="11" width="3" height="4" fill="#4ade80" />
        <rect x="19" y="9" width="2" height="2" fill="#bbf7d0" />
      </svg>
    );
  }

  // NORNS: Three hooded sisters in violet cloaks with golden thread
  if (id === "norns") {
    return (
      <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
        {/* Left Norn */}
        <rect x="2" y="7" width="6" height="11" fill="#4c1d95" />
        <rect x="3" y="9" width="4" height="4" fill="#fcd5b5" />
        {/* Center Norn */}
        <rect x="9" y="5" width="6" height="13" fill="#6d28d9" />
        <rect x="10" y="7" width="4" height="4" fill="#fcd5b5" />
        {/* Right Norn */}
        <rect x="16" y="7" width="6" height="11" fill="#4c1d95" />
        <rect x="17" y="9" width="4" height="4" fill="#fcd5b5" />
        {/* Golden Thread of Destiny */}
        <rect x="3" y="17" width="18" height="2" fill="#f3c969" />
        <rect x="6" y="19" width="12" height="1" fill="#ffd97d" />
      </svg>
    );
  }

  // TYR: Dark bearded warrior, steel & gold armor, crimson cloak, upright broadsword
  return (
    <svg viewBox="0 0 24 24" shapeRendering="crispEdges" className={className} fill="none">
      {/* Hair & Face */}
      <rect x="8" y="4" width="8" height="4" fill="#451a03" />
      <rect x="8" y="8" width="8" height="4" fill="#fcd5b5" />
      <rect x="9" y="9" width="2" height="1" fill="#1e293b" />
      <rect x="13" y="9" width="2" height="1" fill="#1e293b" />
      {/* Dark Beard */}
      <rect x="8" y="12" width="8" height="4" fill="#451a03" />
      {/* Crimson Cloak & Steel/Gold Armor */}
      <rect x="4" y="16" width="16" height="7" fill="#991b1b" />
      <rect x="7" y="16" width="10" height="7" fill="#64748b" />
      <rect x="8" y="17" width="8" height="2" fill="#f3c969" />
      {/* Upright Broadsword */}
      <rect x="19" y="3" width="2" height="12" fill="#e2e8f0" />
      <rect x="17" y="15" width="6" height="2" fill="#f3c969" />
      <rect x="19" y="17" width="2" height="4" fill="#78350f" />
    </svg>
  );
}
