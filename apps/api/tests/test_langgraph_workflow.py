"""End-to-end tests for the 6-agent LangGraph workflow, Heimdall events, and approvals."""

import json
import re
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.contracts import get_storage_backend
from app.main import app
from app.rag.embeddings import DeterministicTestEmbeddingProvider, get_embedding_provider
from app.services.llm import LLMProvider, get_llm_provider
from app.services.storage import LocalStorageBackend

SAMPLE_CONTRACT = (
    Path(__file__).resolve().parents[3] / "data" / "sample-contracts" / "sample_vendor_nda.txt"
)


class FakeMultiAgentLLMProvider(LLMProvider):
    """Test double responding appropriately for Thor, Loki, and Heimdall prompts."""

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
    ) -> str:
        match = re.search(r'chunk_id="([^"]+)"', user_prompt)
        chunk_id = match.group(1) if match else str(uuid.uuid4())

        if "Thor" in system_prompt:
            return json.dumps(
                {
                    "parties": ["Acme Cloud Corp", "Northstar Data Systems LLC"],
                    "effective_date": "2026-01-15",
                    "initial_term_months": 12,
                    "renewal_notice_days": 60,
                    "clauses": [
                        {
                            "clause_reference": "2.1",
                            "category": "renewal",
                            "title": "Term and Auto-Renewal",
                            "summary": "12-month term auto-renews unless 60 days notice is given.",
                            "raw_text": "automatically renew for successive twelve (12) month periods",
                            "page_number": 1,
                            "confidence": 0.92,
                            "evidence": {
                                "chunk_id": chunk_id,
                                "clause_reference": "2.1",
                                "page_number": 1,
                                "quote": "at least sixty (60) days prior to the end of the then-current term",
                            },
                        }
                    ],
                    "obligations": [
                        {
                            "obligated_party": "Acme Cloud Corp",
                            "description": "Pay undisputed invoices within 30 days.",
                            "due_date": None,
                            "recurrence": "Net 30",
                            "penalty_summary": "1.5% per month overdue interest",
                            "confidence": 0.9,
                            "evidence": {
                                "chunk_id": chunk_id,
                                "clause_reference": "3.1",
                                "page_number": 1,
                                "quote": "within thirty (30) days of receipt (Net 30)",
                            },
                        }
                    ],
                }
            )

        if "Loki" in system_prompt:
            return json.dumps(
                {
                    "risk_findings": [
                        {
                            "severity": "High",
                            "score": 82.0,
                            "category": "liability",
                            "title": "Low 3-Month Liability Cap",
                            "description": "Vendor liability is capped at only 3 months of fees.",
                            "recommendation": "Negotiate cap up to 12 months of fees.",
                            "confidence": 0.88,
                            "evidence_refs": [
                                {
                                    "chunk_id": chunk_id,
                                    "clause_reference": "5.1",
                                    "page_number": 1,
                                    "quote": "shall not exceed the fees paid by Client in the three (3) months",
                                }
                            ],
                        }
                    ],
                    "missing_protections": ["No explicit data breach notification SLA"],
                }
            )

        # Heimdall
        return json.dumps(
            {
                "severity": "High",
                "impact_summary": "Delayed invoice triggers 1.5% monthly interest under Section 3.1.",
                "affected_clauses": ["3.1"],
                "recommended_action": "Expedite AP approval before Net 30 deadline.",
                "evidence_refs": [
                    {
                        "chunk_id": chunk_id,
                        "clause_reference": "3.1",
                        "page_number": 1,
                        "quote": "Overdue amounts shall accrue interest at 1.5% per month.",
                    }
                ],
            }
        )


def test_full_six_agent_workflow_events_and_approvals(tmp_path: Path) -> None:
    """Run Odin->Thor->Norns->Loki->Tyr->Odin, Heimdall event check, and human approval."""
    app.dependency_overrides[get_embedding_provider] = lambda: DeterministicTestEmbeddingProvider()
    app.dependency_overrides[get_storage_backend] = lambda: LocalStorageBackend(tmp_path)
    app.dependency_overrides[get_llm_provider] = lambda: FakeMultiAgentLLMProvider()

    try:
        with TestClient(app) as client:
            reg = client.post(
                "/api/v1/auth/register",
                json={
                    "email": f"agents-{uuid.uuid4().hex[:8]}@example.com",
                    "password": "StrongPassword123!",
                    "full_name": "Agent Tester",
                    "organization_name": "Valhalla Legal",
                },
            )
            headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

            contract = client.post(
                "/api/v1/contracts",
                headers=headers,
                json={"title": "Northstar Vendor NDA", "contract_type": "nda"},
            ).json()
            contract_id = contract["id"]

            upload = client.post(
                f"/api/v1/contracts/{contract_id}/documents",
                headers=headers,
                files={
                    "file": (
                        "sample_vendor_nda.txt",
                        SAMPLE_CONTRACT.read_bytes(),
                        "text/plain",
                    )
                },
            )
            assert upload.status_code == 201

            # 1. Trigger 6-agent LangGraph analysis
            run_resp = client.post(f"/api/v1/contracts/{contract_id}/analyze", headers=headers)
            assert run_resp.status_code == 200, run_resp.text
            run_data = run_resp.json()
            assert run_data["status"] == "completed"

            # 2. Fetch persisted analysis & audit messages
            analysis_resp = client.get(
                f"/api/v1/contracts/{contract_id}/analysis", headers=headers
            )
            assert analysis_resp.status_code == 200
            analysis = analysis_resp.json()
            assert analysis["overall_risk_level"] == "High"
            assert len(analysis["clauses"]) == 1
            assert len(analysis["obligations"]) == 1
            assert len(analysis["timeline_items"]) >= 2
            assert any(t["notice_deadline"] == "2026-11-16" for t in analysis["timeline_items"])
            assert len(analysis["risk_findings"]) == 1
            assert len(analysis["approvals"]) == 1
            assert len(analysis["agent_messages"]) == 6  # Odin plan, Thor, Norns, Loki, Tyr, Odin synth

            # 3. Human approves Tyr's pending gate
            approval_id = analysis["approvals"][0]["id"]
            decide_resp = client.post(
                f"/api/v1/approvals/{approval_id}/decide",
                headers=headers,
                json={"decision": "approved", "note": "Escalate liability cap to legal."},
            )
            assert decide_resp.status_code == 200
            assert decide_resp.json()["status"] == "approved"

            # 4. Heimdall evaluates an incoming event
            event_resp = client.post(
                f"/api/v1/contracts/{contract_id}/events",
                headers=headers,
                json={
                    "event_type": "billing",
                    "title": "Invoice #1042 delayed by 15 days",
                    "description": "Accounts payable delayed payment past Net 30.",
                },
            )
            assert event_resp.status_code == 200, event_resp.text
            assert event_resp.json()["alert"]["severity"] == "High"
    finally:
        app.dependency_overrides.clear()
