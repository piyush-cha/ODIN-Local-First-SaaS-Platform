"""LangGraph multi-agent state machine for ODIN contract analysis."""

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.loki import run_loki
from app.agents.norns import run_norns
from app.agents.odin import build_analysis_plan, synthesize_executive_report
from app.agents.thor import run_thor
from app.agents.tyr import run_tyr
from app.database.models import DocumentChunk
from app.schemas.agents import (
    LokiReviewOutput,
    NornsTimelineOutput,
    ThorExtractionOutput,
    TyrDecisionOutput,
)
from app.services.llm import LLMProvider


class AnalysisGraphState(TypedDict, total=False):
    """Shared workflow state passed across Odin, Thor, Norns, Loki, and Tyr."""

    contract_id: str
    contract_title: str
    chunks: list[DocumentChunk]
    thor_output: ThorExtractionOutput | None
    norns_output: NornsTimelineOutput | None
    loki_output: LokiReviewOutput | None
    tyr_output: TyrDecisionOutput | None
    executive_summary: str | None
    agent_logs: list[dict[str, Any]]
    retry_count: int
    max_retries: int
    error: str | None


def build_contract_analysis_graph(llm: LLMProvider):
    """Compile the LangGraph workflow with bounded retries and conditional routing."""

    async def odin_plan_node(state: AnalysisGraphState) -> dict[str, Any]:
        chunks = state.get("chunks", [])
        plan = build_analysis_plan(state["contract_title"], len(chunks))
        logs = list(state.get("agent_logs", []))
        logs.append(
            {
                "agent_name": "Odin",
                "stage": "plan",
                "status": "completed",
                "summary": plan,
                "evidence_refs": [],
                "tool_calls_summary": ["build_analysis_plan"],
                "confidence": 1.0,
                "error_detail": None,
            }
        )
        return {"agent_logs": logs, "error": None if chunks else "No indexed chunks found."}

    async def thor_extract_node(state: AnalysisGraphState) -> dict[str, Any]:
        logs = list(state.get("agent_logs", []))
        retries = state.get("retry_count", 0)
        try:
            thor_out = await run_thor(state["chunks"], llm)
            logs.append(
                {
                    "agent_name": "Thor",
                    "stage": "extract",
                    "status": "completed",
                    "summary": (
                        f"Extracted {len(thor_out.clauses)} clause(s), "
                        f"{len(thor_out.obligations)} obligation(s), "
                        f"{len(thor_out.parties)} party/parties."
                    ),
                    "evidence_refs": [
                        c.evidence.model_dump() for c in thor_out.clauses
                    ],
                    "tool_calls_summary": ["llm.extract_clauses_and_obligations"],
                    "confidence": 0.85 if thor_out.clauses else 0.4,
                    "error_detail": None,
                }
            )
            return {"thor_output": thor_out, "agent_logs": logs, "error": None}
        except Exception as exc:
            logs.append(
                {
                    "agent_name": "Thor",
                    "stage": "extract",
                    "status": "retrying" if retries < state.get("max_retries", 1) else "failed",
                    "summary": f"Thor extraction attempt {retries + 1} failed.",
                    "evidence_refs": [],
                    "tool_calls_summary": ["llm.extract_clauses_and_obligations"],
                    "confidence": 0.0,
                    "error_detail": str(exc),
                }
            )
            return {
                "retry_count": retries + 1,
                "agent_logs": logs,
                "error": str(exc),
            }

    async def norns_timeline_node(state: AnalysisGraphState) -> dict[str, Any]:
        thor_out = state["thor_output"] or ThorExtractionOutput()
        norns_out = run_norns(thor_out)
        logs = list(state.get("agent_logs", []))
        logs.append(
            {
                "agent_name": "Norns",
                "stage": "timeline",
                "status": "completed",
                "summary": f"Computed {len(norns_out.timeline_items)} deterministic timeline item(s).",
                "evidence_refs": [],
                "tool_calls_summary": ["calculate_renewal_window", "add_months"],
                "confidence": 1.0,
                "error_detail": None,
            }
        )
        return {"norns_output": norns_out, "agent_logs": logs}

    async def loki_review_node(state: AnalysisGraphState) -> dict[str, Any]:
        thor_out = state["thor_output"] or ThorExtractionOutput()
        norns_out = state["norns_output"] or NornsTimelineOutput()
        loki_out = await run_loki(state["chunks"], thor_out, norns_out, llm)
        logs = list(state.get("agent_logs", []))
        logs.append(
            {
                "agent_name": "Loki",
                "stage": "adversarial_review",
                "status": "completed",
                "summary": (
                    f"Identified {len(loki_out.risk_findings)} risk(s) and "
                    f"{len(loki_out.missing_protections)} missing protection(s)."
                ),
                "evidence_refs": [
                    ref.model_dump()
                    for finding in loki_out.risk_findings
                    for ref in finding.evidence_refs
                ],
                "tool_calls_summary": ["llm.adversarial_risk_review"],
                "confidence": 0.8 if loki_out.risk_findings else 0.5,
                "error_detail": None,
            }
        )
        return {"loki_output": loki_out, "agent_logs": logs}

    async def tyr_arbitrate_node(state: AnalysisGraphState) -> dict[str, Any]:
        loki_out = state["loki_output"] or LokiReviewOutput()
        tyr_out = run_tyr(loki_out)
        logs = list(state.get("agent_logs", []))
        logs.append(
            {
                "agent_name": "Tyr",
                "stage": "arbitration",
                "status": "completed",
                "summary": (
                    f"Arbitrated {len(tyr_out.arbitrated_findings)} finding(s); "
                    f"overall risk {tyr_out.overall_risk_level} ({tyr_out.overall_score}/100)."
                ),
                "evidence_refs": [
                    ref.model_dump()
                    for finding in tyr_out.arbitrated_findings
                    for ref in finding.evidence_refs
                ],
                "tool_calls_summary": ["arbitrate_risk_and_approval_gate"],
                "confidence": 0.9,
                "error_detail": None,
            }
        )
        return {"tyr_output": tyr_out, "agent_logs": logs}

    async def odin_synthesize_node(state: AnalysisGraphState) -> dict[str, Any]:
        thor_out = state["thor_output"] or ThorExtractionOutput()
        norns_out = state["norns_output"] or NornsTimelineOutput()
        loki_out = state["loki_output"] or LokiReviewOutput()
        tyr_out = state["tyr_output"] or TyrDecisionOutput(
            overall_risk_level="Low",
            overall_score=0.0,
        )
        summary = synthesize_executive_report(
            contract_title=state["contract_title"],
            thor=thor_out,
            norns=norns_out,
            loki=loki_out,
            tyr=tyr_out,
        )
        logs = list(state.get("agent_logs", []))
        logs.append(
            {
                "agent_name": "Odin",
                "stage": "synthesize",
                "status": "completed",
                "summary": summary,
                "evidence_refs": [],
                "tool_calls_summary": ["synthesize_executive_report"],
                "confidence": 0.95,
                "error_detail": None,
            }
        )
        return {"executive_summary": summary, "agent_logs": logs}

    def route_after_plan(state: AnalysisGraphState) -> str:
        return END if state.get("error") else "thor_extract"

    def route_after_thor(state: AnalysisGraphState) -> str:
        if state.get("error"):
            if state.get("retry_count", 0) <= state.get("max_retries", 1):
                return "thor_extract"
            return END
        return "norns_timeline"

    graph = StateGraph(AnalysisGraphState)
    graph.add_node("odin_plan", odin_plan_node)
    graph.add_node("thor_extract", thor_extract_node)
    graph.add_node("norns_timeline", norns_timeline_node)
    graph.add_node("loki_review", loki_review_node)
    graph.add_node("tyr_arbitrate", tyr_arbitrate_node)
    graph.add_node("odin_synthesize", odin_synthesize_node)

    graph.set_entry_point("odin_plan")
    graph.add_conditional_edges("odin_plan", route_after_plan, {"thor_extract": "thor_extract", END: END})
    graph.add_conditional_edges(
        "thor_extract",
        route_after_thor,
        {"thor_extract": "thor_extract", "norns_timeline": "norns_timeline", END: END},
    )
    graph.add_edge("norns_timeline", "loki_review")
    graph.add_edge("loki_review", "tyr_arbitrate")
    graph.add_edge("tyr_arbitrate", "odin_synthesize")
    graph.add_edge("odin_synthesize", END)

    return graph.compile()
