"""Strict Pydantic schemas for the 6 ODIN agents, runs, and approvals."""

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

RiskSeverity = Literal["Critical", "High", "Medium", "Low"]


class EvidenceRef(BaseModel):
    """Reference to an exact chunk supporting an agent claim."""

    chunk_id: str
    clause_reference: str | None = None
    page_number: int | None = None
    quote: str = Field(min_length=1, max_length=600)


class ExtractedClauseItem(BaseModel):
    """Structured clause extracted by Thor."""

    clause_reference: str | None = None
    category: str
    title: str
    summary: str
    raw_text: str
    page_number: int | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: EvidenceRef


class ExtractedObligationItem(BaseModel):
    """Structured obligation extracted by Thor."""

    obligated_party: str
    description: str
    due_date: date | None = None
    recurrence: str | None = None
    penalty_summary: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: EvidenceRef


class ThorExtractionOutput(BaseModel):
    """Output contract for Thor (Contract Extraction Specialist)."""

    parties: list[str] = Field(default_factory=list)
    effective_date: date | None = None
    initial_term_months: int | None = None
    renewal_notice_days: int | None = None
    clauses: list[ExtractedClauseItem] = Field(default_factory=list)
    obligations: list[ExtractedObligationItem] = Field(default_factory=list)


class TimelineItemOutput(BaseModel):
    """Deterministic milestone or deadline produced by Norns."""

    item_type: str
    title: str
    event_date: date
    notice_deadline: date | None = None
    worst_case_impact: str | None = None
    calculation_basis: str


class NornsTimelineOutput(BaseModel):
    """Output contract for Norns (Timeline & Obligation Intelligence)."""

    timeline_items: list[TimelineItemOutput] = Field(default_factory=list)


class RiskFindingOutput(BaseModel):
    """Risk or ambiguity identified by Loki or arbitrated by Tyr."""

    severity: RiskSeverity
    score: float = Field(ge=0.0, le=100.0)
    category: str
    title: str
    description: str
    recommendation: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_refs: list[EvidenceRef] = Field(default_factory=list)


class LokiReviewOutput(BaseModel):
    """Output contract for Loki (Adversarial Review Agent)."""

    risk_findings: list[RiskFindingOutput] = Field(default_factory=list)
    missing_protections: list[str] = Field(default_factory=list)


class TyrDecisionOutput(BaseModel):
    """Output contract for Tyr (Arbitration & Decision Support)."""

    overall_risk_level: RiskSeverity
    overall_score: float = Field(ge=0.0, le=100.0)
    arbitrated_findings: list[RiskFindingOutput] = Field(default_factory=list)
    requires_human_approval: bool = False
    approval_title: str | None = None
    approval_rationale: str | None = None


class HeimdallAlertOutput(BaseModel):
    """Output contract for Heimdall (Event Monitoring Agent)."""

    affected_contract_id: uuid.UUID | None = None
    severity: RiskSeverity
    impact_summary: str
    affected_clauses: list[str] = Field(default_factory=list)
    recommended_action: str
    evidence_refs: list[EvidenceRef] = Field(default_factory=list)


class AgentMessageOut(BaseModel):
    """Auditable execution record for a single agent step."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_name: str
    stage: str
    status: str
    summary: str
    evidence_refs: list
    tool_calls_summary: list
    confidence: float | None
    error_detail: str | None
    created_at: datetime


class AgentRunOut(BaseModel):
    """Workflow run status and state summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    contract_id: uuid.UUID | None
    workflow_name: str
    thread_id: str
    status: str
    current_stage: str | None
    retry_count: int
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None


class ApprovalOut(BaseModel):
    """Human-in-the-loop approval request."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_run_id: uuid.UUID | None
    contract_id: uuid.UUID | None
    action_type: str
    title: str
    rationale: str
    status: str
    decided_at: datetime | None
    decision_note: str | None
