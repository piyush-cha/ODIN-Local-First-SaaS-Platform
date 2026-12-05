"""Tyr: Arbitration & Decision Support agent with human-approval gating."""

from app.schemas.agents import (
    LokiReviewOutput,
    RiskFindingOutput,
    RiskSeverity,
    TyrDecisionOutput,
)

SEVERITY_ORDER: dict[RiskSeverity, int] = {
    "Critical": 4,
    "High": 3,
    "Medium": 2,
    "Low": 1,
}


def run_tyr(loki_output: LokiReviewOutput) -> TyrDecisionOutput:
    """Arbitrate findings by evidence quality, compute final risk score, and gate approvals."""
    # Only keep findings that have verified evidence_refs and reasonable confidence
    arbitrated: list[RiskFindingOutput] = [
        finding
        for finding in loki_output.risk_findings
        if len(finding.evidence_refs) > 0 and finding.confidence >= 0.4
    ]

    if not arbitrated:
        return TyrDecisionOutput(
            overall_risk_level="Low",
            overall_score=15.0,
            arbitrated_findings=[],
            requires_human_approval=False,
        )

    highest_finding = max(
        arbitrated,
        key=lambda f: (SEVERITY_ORDER[f.severity], f.score),
    )
    avg_score = sum(f.score for f in arbitrated) / len(arbitrated)
    overall_score = round(max(highest_finding.score * 0.7 + avg_score * 0.3, highest_finding.score), 2)
    overall_level = highest_finding.severity

    requires_approval = overall_level in ("Critical", "High")
    approval_title = (
        f"Human Review Required: {overall_level} Risk ({highest_finding.title})"
        if requires_approval
        else None
    )
    approval_rationale = (
        f"Tyr arbitrated {len(arbitrated)} evidence-backed finding(s). "
        f"Highest risk: {highest_finding.title} (score {highest_finding.score}). "
        f"Recommended action: {highest_finding.recommendation}"
        if requires_approval
        else None
    )

    return TyrDecisionOutput(
        overall_risk_level=overall_level,
        overall_score=min(100.0, overall_score),
        arbitrated_findings=arbitrated,
        requires_human_approval=requires_approval,
        approval_title=approval_title,
        approval_rationale=approval_rationale,
    )
