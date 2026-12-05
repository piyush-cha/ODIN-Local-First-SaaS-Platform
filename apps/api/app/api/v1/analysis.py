"""API routes for multi-agent contract analysis, runs, Heimdall events, and approvals."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import TenantContext, get_current_tenant
from app.database.models import (
    AgentMessage,
    AgentRun,
    Approval,
    AuditLog,
    Clause,
    Obligation,
    RiskFinding,
    TimelineItem,
)
from app.database.session import get_db
from app.rag.embeddings import EmbeddingProvider, get_embedding_provider
from app.repositories.contracts import ContractRepository
from app.schemas.agents import AgentMessageOut, AgentRunOut, ApprovalOut, HeimdallAlertOutput
from app.services.analysis_service import AnalysisService
from app.services.llm import LLMProvider, get_llm_provider

router = APIRouter(tags=["analysis"])


class EventCreateRequest(BaseModel):
    """External or user-reported event to evaluate against a contract."""

    event_type: str = Field(default="operational", max_length=100)
    title: str = Field(min_length=3, max_length=500)
    description: str = Field(min_length=5, max_length=4000)


class EventResponse(BaseModel):
    """Persisted event and Heimdall's evidence-backed impact alert."""

    event_id: uuid.UUID
    alert: HeimdallAlertOutput


class ApprovalDecisionRequest(BaseModel):
    """Human decision on a pending Tyr approval request."""

    decision: str = Field(pattern="^(approved|rejected)$")
    note: str | None = Field(default=None, max_length=2000)


@router.post("/contracts/{contract_id}/analyze", response_model=AgentRunOut)
async def analyze_contract(
    contract_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
    llm: LLMProvider = Depends(get_llm_provider),
) -> AgentRunOut:
    """Run the 6-agent LangGraph workflow on an ingested contract."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(tenant.organization_id, contract_id)
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    service = AnalysisService(db=db, llm=llm)
    run = await service.run_contract_analysis(
        organization_id=tenant.organization_id,
        user_id=tenant.user_id,
        contract=contract,
    )
    return AgentRunOut.model_validate(run)


@router.get("/contracts/{contract_id}/analysis")
async def get_contract_analysis(
    contract_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Return structured clauses, obligations, timelines, risks, approvals, and agent logs."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(tenant.organization_id, contract_id)
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    clauses = (
        await db.execute(
            select(Clause).where(
                Clause.organization_id == tenant.organization_id,
                Clause.contract_id == contract_id,
            )
        )
    ).scalars().all()
    obligations = (
        await db.execute(
            select(Obligation).where(
                Obligation.organization_id == tenant.organization_id,
                Obligation.contract_id == contract_id,
            )
        )
    ).scalars().all()
    timeline_items = (
        await db.execute(
            select(TimelineItem).where(
                TimelineItem.organization_id == tenant.organization_id,
                TimelineItem.contract_id == contract_id,
            )
        )
    ).scalars().all()
    risk_findings = (
        await db.execute(
            select(RiskFinding).where(
                RiskFinding.organization_id == tenant.organization_id,
                RiskFinding.contract_id == contract_id,
            )
        )
    ).scalars().all()
    approvals = (
        await db.execute(
            select(Approval).where(
                Approval.organization_id == tenant.organization_id,
                Approval.contract_id == contract_id,
            )
        )
    ).scalars().all()
    latest_run = (
        await db.execute(
            select(AgentRun)
            .where(
                AgentRun.organization_id == tenant.organization_id,
                AgentRun.contract_id == contract_id,
            )
            .order_by(AgentRun.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    messages: list[AgentMessage] = []
    if latest_run is not None:
        messages = list(
            (
                await db.execute(
                    select(AgentMessage)
                    .where(
                        AgentMessage.organization_id == tenant.organization_id,
                        AgentMessage.agent_run_id == latest_run.id,
                    )
                    .order_by(AgentMessage.created_at.asc())
                )
            )
            .scalars()
            .all()
        )

    return {
        "contract_id": str(contract.id),
        "overall_risk_level": contract.overall_risk_level,
        "status": contract.status,
        "clauses": [
            {
                "id": str(c.id),
                "clause_reference": c.clause_reference,
                "category": c.category,
                "title": c.title,
                "summary": c.summary,
                "page_number": c.page_number,
                "confidence": c.confidence,
            }
            for c in clauses
        ],
        "obligations": [
            {
                "id": str(o.id),
                "obligated_party": o.obligated_party,
                "description": o.description,
                "recurrence": o.recurrence,
                "penalty_summary": o.penalty_summary,
                "status": o.status,
                "confidence": o.confidence,
            }
            for o in obligations
        ],
        "timeline_items": [
            {
                "id": str(t.id),
                "item_type": t.item_type,
                "title": t.title,
                "event_date": t.event_date.isoformat(),
                "notice_deadline": t.notice_deadline.isoformat() if t.notice_deadline else None,
                "worst_case_impact": t.worst_case_impact,
                "calculation_basis": t.calculation_basis,
            }
            for t in timeline_items
        ],
        "risk_findings": [
            {
                "id": str(r.id),
                "severity": r.severity,
                "score": r.score,
                "category": r.category,
                "title": r.title,
                "description": r.description,
                "recommendation": r.recommendation,
                "confidence": r.confidence,
            }
            for r in risk_findings
        ],
        "approvals": [ApprovalOut.model_validate(a).model_dump() for a in approvals],
        "latest_run": AgentRunOut.model_validate(latest_run).model_dump() if latest_run else None,
        "agent_messages": [AgentMessageOut.model_validate(m).model_dump() for m in messages],
    }


@router.get("/runs/{run_id}")
async def get_agent_run(
    run_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Return workflow run status and auditable agent execution records."""
    run = (
        await db.execute(
            select(AgentRun).where(
                AgentRun.id == run_id,
                AgentRun.organization_id == tenant.organization_id,
            )
        )
    ).scalar_one_or_none()
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent run not found.")

    messages = (
        await db.execute(
            select(AgentMessage)
            .where(
                AgentMessage.agent_run_id == run.id,
                AgentMessage.organization_id == tenant.organization_id,
            )
            .order_by(AgentMessage.created_at.asc())
        )
    ).scalars().all()

    return {
        "run": AgentRunOut.model_validate(run).model_dump(),
        "messages": [AgentMessageOut.model_validate(m).model_dump() for m in messages],
    }


@router.post("/contracts/{contract_id}/events", response_model=EventResponse)
async def evaluate_contract_event(
    contract_id: uuid.UUID,
    payload: EventCreateRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
    embedder: EmbeddingProvider = Depends(get_embedding_provider),
    llm: LLMProvider = Depends(get_llm_provider),
) -> EventResponse:
    """Evaluate an incoming event against a contract using Heimdall."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(tenant.organization_id, contract_id)
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    service = AnalysisService(db=db, llm=llm)
    event_row, alert = await service.process_event_for_contract(
        organization_id=tenant.organization_id,
        user_id=tenant.user_id,
        contract=contract,
        event_type=payload.event_type,
        title=payload.title,
        description=payload.description,
        embedder=embedder,
    )
    return EventResponse(event_id=event_row.id, alert=alert)


@router.get("/approvals", response_model=list[ApprovalOut])
async def list_approvals(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> list[ApprovalOut]:
    """List human-in-the-loop approval requests for the organization."""
    rows = (
        await db.execute(
            select(Approval)
            .where(Approval.organization_id == tenant.organization_id)
            .order_by(Approval.created_at.desc())
        )
    ).scalars().all()
    return [ApprovalOut.model_validate(r) for r in rows]


@router.post("/approvals/{approval_id}/decide", response_model=ApprovalOut)
async def decide_approval(
    approval_id: uuid.UUID,
    payload: ApprovalDecisionRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> ApprovalOut:
    """Approve or reject a pending human-in-the-loop gate and record an AuditLog."""
    approval = (
        await db.execute(
            select(Approval).where(
                Approval.id == approval_id,
                Approval.organization_id == tenant.organization_id,
            )
        )
    ).scalar_one_or_none()
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval not found.")
    if approval.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Approval already decided as '{approval.status}'.",
        )

    approval.status = payload.decision
    approval.decided_by_user_id = tenant.user_id
    approval.decided_at = datetime.now(UTC)
    approval.decision_note = payload.note

    db.add(
        AuditLog(
            organization_id=tenant.organization_id,
            actor_user_id=tenant.user_id,
            actor_type="user",
            action=f"approval.{payload.decision}",
            resource_type="approval",
            resource_id=approval.id,
            details_json={"note": payload.note},
        )
    )
    await db.commit()
    await db.refresh(approval)
    return ApprovalOut.model_validate(approval)


@router.get("/contracts/{contract_id}/report")
async def generate_contract_report(
    contract_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Generate a structured Markdown + JSON executive decision-support report."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(tenant.organization_id, contract_id)
    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found.")

    analysis = await get_contract_analysis(contract_id=contract_id, tenant=tenant, db=db)

    lines = [
        f"# ODIN Executive Contract Report: {contract.title}",
        f"- **Type**: {contract.contract_type}",
        f"- **Counterparty**: {contract.counterparty_name or 'Unspecified'}",
        f"- **Overall Risk**: {analysis['overall_risk_level'] or 'Pending'}",
        "",
        "## Risk Findings",
    ]
    for rf in analysis["risk_findings"]:
        lines.append(
            f"- **[{rf['severity']} | {rf['score']}/100] {rf['title']}**: {rf['description']} "
            f"*(Recommendation: {rf['recommendation']})*"
        )
    if not analysis["risk_findings"]:
        lines.append("- No risk findings recorded.")

    lines.extend(["", "## Timeline & Deadlines (Norns)"])
    for tl in analysis["timeline_items"]:
        cutoff = f" | Notice Cutoff: {tl['notice_deadline']}" if tl["notice_deadline"] else ""
        lines.append(f"- **{tl['title']}**: {tl['event_date']}{cutoff}")
    if not analysis["timeline_items"]:
        lines.append("- No timeline items recorded.")

    lines.extend(
        [
            "",
            "---",
            "*Disclaimer: ODIN provides AI-assisted decision support only and does not replace qualified legal advice.*",
        ]
    )

    return {
        "contract_id": str(contract.id),
        "title": contract.title,
        "markdown": "\n".join(lines),
        "analysis": analysis,
    }
