"""End-to-end tests for contract creation, document ingestion, and tenant isolation."""

import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.contracts import get_storage_backend
from app.main import app
from app.rag.embeddings import DeterministicTestEmbeddingProvider, get_embedding_provider
from app.services.storage import LocalStorageBackend

SAMPLE_CONTRACT = (
    Path(__file__).resolve().parents[3] / "data" / "sample-contracts" / "sample_vendor_nda.txt"
)


def _register_org(client: TestClient, org_name: str) -> tuple[str, str]:
    email = f"user-{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123!",
            "full_name": "Test User",
            "organization_name": org_name,
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return data["access_token"], data["organization_id"]


def test_contract_upload_ingestion_and_tenant_isolation(tmp_path: Path) -> None:
    """Verify full upload -> parse -> chunk -> pgvector store and cross-tenant isolation."""
    app.dependency_overrides[get_embedding_provider] = lambda: DeterministicTestEmbeddingProvider()
    app.dependency_overrides[get_storage_backend] = lambda: LocalStorageBackend(tmp_path)

    try:
        with TestClient(app) as client:
            token_a, _ = _register_org(client, "Org Alpha")
            token_b, _ = _register_org(client, "Org Beta")

            headers_a = {"Authorization": f"Bearer {token_a}"}
            headers_b = {"Authorization": f"Bearer {token_b}"}

            # 1. Org A creates a contract
            create_resp = client.post(
                "/api/v1/contracts",
                headers=headers_a,
                json={
                    "title": "Northstar Vendor NDA",
                    "contract_type": "nda",
                    "counterparty_name": "Northstar Data Systems LLC",
                },
            )
            assert create_resp.status_code == 201, create_resp.text
            contract_id = create_resp.json()["id"]

            # 2. Org A uploads sample_vendor_nda.txt
            upload_resp = client.post(
                f"/api/v1/contracts/{contract_id}/documents",
                headers=headers_a,
                files={
                    "file": (
                        "sample_vendor_nda.txt",
                        SAMPLE_CONTRACT.read_bytes(),
                        "text/plain",
                    )
                },
            )
            assert upload_resp.status_code == 201, upload_resp.text
            doc = upload_resp.json()
            assert doc["ingestion_status"] == "completed"
            assert doc["page_count"] == 1

            # 3. Org A inspects chunks with clause provenance
            chunks_resp = client.get(f"/api/v1/contracts/{contract_id}/chunks", headers=headers_a)
            assert chunks_resp.status_code == 200
            chunks = chunks_resp.json()
            assert len(chunks) >= 5
            assert any(c["clause_reference"] == "2.1" for c in chunks)

            # 4. Org B must NOT be able to access Org A's contract or chunks
            forbidden_detail = client.get(f"/api/v1/contracts/{contract_id}", headers=headers_b)
            assert forbidden_detail.status_code == 404

            forbidden_chunks = client.get(
                f"/api/v1/contracts/{contract_id}/chunks", headers=headers_b
            )
            assert forbidden_chunks.status_code == 404
    finally:
        app.dependency_overrides.clear()
