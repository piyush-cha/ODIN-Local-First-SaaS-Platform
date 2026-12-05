"""Odin: Central Orchestrator for planning and executive synthesis."""

from app.schemas.agents import (
    LokiReviewOutput,
    NornsTimelineOutput,
    ThorExtractionOutput,
    TyrDecisionOutput,
)


def build_analysis_plan(contract_title: str, chunk_count: int) -> str:
    """Create a deterministic execution plan for the multi-agent workflow."""
    return (
        f"Odin planned analysis for '{contract_title}' across {chunk_count} indexed chunk(s): "
        "1) Thor extraction -> 2) Norns deterministic timeline -> "
        "3) Loki adversarial review -> 4) Tyr arbitration & approval gating."
    )


def synthesize_executive_report(
    contract_title: str,
    thor: ThorExtractionOutput,
    norns: NornsTimelineOutput,
    loki: LokiReviewOutput,
    tyr: TyrDecisionOutput,
) -> str:
    """Synthesize final executive decision-support summary from all agent outputs."""
    parties_str = ", ".join(thor.parties) if thor.parties else "Unspecified parties"
    return (
        f"Contract: {contract_title} ({parties_str}). "
        f"Extracted {len(thor.clauses)} clause(s) and {len(thor.obligations)} obligation(s). "
        f"Norns computed {len(norns.timeline_items)} timeline milestone(s). "
        f"Loki flagged {len(loki.risk_findings)} risk(s) and {len(loki.missing_protections)} missing protection(s). "
        f"Tyr arbitrated overall risk as {tyr.overall_risk_level} (score {tyr.overall_score}/100)"
        + ("; human approval requested." if tyr.requires_human_approval else ".")
    )
