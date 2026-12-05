"""Service coordinating LangGraph contract analysis, persistence, and auditability."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.heimdall import run_heimdall
from app.database.models import (
    AgentMessage,
    AgentRun,
    Approval,
    AuditLog,
    Clause,
    Contract,
    Evidence,
    Event,
    Obligation,
    RiskFinding,
    TimelineItem,
)
from app.rag.embeddings import EmbeddingProvider
from app.rag.retriever import HybridRetriever
from app.repositories.contracts import ContractRepository
from app.schemas.agents import HeimdallAlertOutput
from app.services.llm import LLMProvider
from app.workflows.contract_analysis import build_contract_analysis_graph


class AnalysisService:
    """Runs multi-agent analysis and persists structured intelligence with evidence."""

    def __init__(self, db: AsyncSession, llm: LLMProvider) -> None:
        self.db = db
        self.llm = llm
        self.repo = ContractRepository(db)

    async def run_contract_analysis(
        self,
        organization_id: uuid.UUID,
        user_id: uuid.UUID,
        contract: Contract,
    ) -> AgentRun:
        """Execute the 6-agent LangGraph workflow for a contract and persist all outputs."""
        chunks = await self.repo.list_chunks(organization_id, contract.id)
        chunk_lookup = {str(c.id): c for c in chunks}

        run = AgentRun(
            organization_id=organization_id,
            contract_id=contract.id,
            workflow_name="contract_analysis_v1",
            thread_id=f"contract-{contract.id}-{uuid.uuid4().hex[:8]}",
            status="running",
            current_stage="odin_plan",
            started_at=datetime.now(UTC),
        )
        self.db.add(run)
        await self.db.flush()

        compiled = build_contract_analysis_graph(self.llm)
        final_state = await compiled.ainvoke(
            {
                "contract_id": str(contract.id),
                "contract_title": contract.title,
                "chunks": chunks,
                "agent_logs": [],
                "retry_count": 0,
                "max_retries": 1,
            }
        )

        # Persist auditable agent messages
        for entry in final_state.get("agent_logs", []):
            self.db.add(
                AgentMessage(
                    organization_id=organization_id,
                    agent_run_id=run.id,
                    agent_name=entry["agent_name"],
                    stage=entry["stage"],
                    status=entry["status"],
                    summary=entry["summary"],
                    evidence_refs=entry.get("evidence_refs", []),
                    tool_calls_summary=entry.get("tool_calls_summary", []),
                    confidence=entry.get("confidence"),
                    error_detail=entry.get("error_detail"),
                )
            )

        if final_state.get("error"):
            run.status = "failed"
            run.error_message = final_state["error"]
            run.retry_count = final_state.get("retry_count", 0)
            run.completed_at = datetime.now(UTC)
            await self.db.commit()
            await self.db.refresh(run)
            return run

        thor_out = final_state.get("thor_output")
        norns_out = final_state.get("norns_output")
        tyr_out = final_state.get("tyr_output")

        if thor_out:
            if thor_out.effective_date:
                contract.effective_date = thor_out.effective_date
            for cl in thor_out.clauses:
                src_chunk = chunk_lookup.get(cl.evidence.chunk_id)
                if not src_chunk:
                    continue
                clause_row = Clause(
                    organization_id=organization_id,
                    contract_id=contract.id,
                    document_id=src_chunk.document_id,
                    clause_reference=cl.clause_reference,
                    category=cl.category,
                    title=cl.title,
                    summary=cl.summary,
                    raw_text=cl.raw_text,
                    page_number=cl.page_number or src_chunk.page_number,
                    confidence=cl.confidence,
                    is_fact=True,
                )
                self.db.add(clause_row)
                await self.db.flush()
                self.db.add(
                    Evidence(
                        organization_id=organization_id,
                        contract_id=contract.id,
                        document_id=src_chunk.document_id,
                        chunk_id=src_chunk.id,
                        target_type="clause",
                        target_id=clause_row.id,
                        page_number=cl.evidence.page_number or src_chunk.page_number,
                        clause_reference=cl.evidence.clause_reference,
                        quote=cl.evidence.quote,
                    )
                )

            for ob in thor_out.obligations:
                src_chunk = chunk_lookup.get(ob.evidence.chunk_id)
                if not src_chunk:
                    continue
                ob_row = Obligation(
                    organization_id=organization_id,
                    contract_id=contract.id,
                    obligated_party=ob.obligated_party,
                    description=ob.description,
                    due_date=ob.due_date,
                    recurrence=ob.recurrence,
                    penalty_summary=ob.penalty_summary,
                    confidence=ob.confidence,
                )
                self.db.add(ob_row)
                await self.db.flush()
                self.db.add(
                    Evidence(
                        organization_id=organization_id,
                        contract_id=contract.id,
                        document_id=src_chunk.document_id,
                        chunk_id=src_chunk.id,
                        target_type="obligation",
                        target_id=ob_row.id,
                        page_number=ob.evidence.page_number or src_chunk.page_number,
                        clause_reference=ob.evidence.clause_reference,
                        quote=ob.evidence.quote,
                    )
                )

        if norns_out:
            for item in norns_out.timeline_items:
                self.db.add(
                    TimelineItem(
                        organization_id=organization_id,
                        contract_id=contract.id,
                        item_type=item.item_type,
                        title=item.title,
                        event_date=item.event_date,
                        notice_deadline=item.notice_deadline,
                        worst_case_impact=item.worst_case_impact,
                        calculation_basis=item.calculation_basis,
                    )
                )

        if tyr_out:
            contract.overall_risk_level = tyr_out.overall_risk_level
            contract.status = "analyzed"
            for rf in tyr_out.arbitrated_findings:
                rf_row = RiskFinding(
                    organization_id=organization_id,
                    contract_id=contract.id,
                    severity=rf.severity,
                    score=rf.score,
                    category=rf.category,
                    title=rf.title,
                    description=rf.description,
                    recommendation=rf.recommendation,
                    source_agent="Tyr",
                    arbitration_status="confirmed",
                    confidence=rf.confidence,
                )
                self.db.add(rf_row)
                await self.db.flush()
                for ref in rf.evidence_refs:
                    src_chunk = chunk_lookup.get(ref.chunk_id)
                    if src_chunk:
                        self.db.add(
                            Evidence(
                                organization_id=organization_id,
                                contract_id=contract.id,
                                document_id=src_chunk.document_id,
                                chunk_id=src_chunk.id,
                                target_type="risk_finding",
                                target_id=rf_row.id,
                                page_number=ref.page_number or src_chunk.page_number,
                                clause_reference=ref.clause_reference,
                                quote=ref.quote,
                            )
                        )

            if tyr_out.requires_human_approval and tyr_out.approval_title:
                self.db.add(
                    Approval(
                        organization_id=organization_id,
                        agent_run_id=run.id,
                        contract_id=contract.id,
                        action_type="risk_mitigation_review",
                        title=tyr_out.approval_title,
                        rationale=tyr_out.approval_rationale or "High/Critical risk detected.",
                        status="pending",
                    )
                )

        run.status = "completed"
        run.current_stage = "odin_synthesize"
        run.retry_count = final_state.get("retry_count", 0)
        run.completed_at = datetime.now(UTC)
        run.state_snapshot = {
            "executive_summary": final_state.get("executive_summary"),
            "overall_risk_level": contract.overall_risk_level,
        }

        self.db.add(
            AuditLog(
                organization_id=organization_id,
                actor_user_id=user_id,
                actor_type="user",
                action="contract.analyzed",
                resource_type="agent_run",
                resource_id=run.id,
                details_json={
                    "contract_id": str(contract.id),
                    "overall_risk_level": contract.overall_risk_level,
                },
            )
        )
        await self.db.commit()
        await self.db.refresh(run)
        return run

    async def process_event_for_contract(
        self,
        organization_id: uuid.UUID,
        user_id: uuid.UUID,
        contract: Contract,
        event_type: str,
        title: str,
        description: str,
        embedder: EmbeddingProvider,
    ) -> tuple[Event, HeimdallAlertOutput]:
        """Run Heimdall on an incoming event and persist the Event record."""
        retriever = HybridRetriever(db=self.db, embedder=embedder)
        alert = await run_heimdall(
            organization_id=organization_id,
            contract_id=contract.id,
            event_title=title,
            event_description=description,
            retriever=retriever,
            llm=self.llm,
        )
        event_row = Event(
            organization_id=organization_id,
            contract_id=contract.id,
            event_type=event_type,
            title=title,
            description=description,
            occurred_at=datetime.now(UTC),
            impact_summary=alert.impact_summary,
            severity=alert.severity,
            status="open",
        )
        self.db.add(event_row)
        self.db.add(
            AuditLog(
                organization_id=organization_id,
                actor_user_id=user_id,
                actor_type="user",
                action="event.evaluated",
                resource_type="contract",
                resource_id=contract.id,
                details_json={"event_title": title, "severity": alert.severity},
            )
        )
        await self.db.commit()
        await self.db.refresh(event_row)
        return event_row, alert
