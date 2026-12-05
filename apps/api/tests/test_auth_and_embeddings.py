"""Unit tests for password hashing, JWT scoping, and embedding contracts."""

import math
import uuid

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.main import app
from app.rag.embeddings import DeterministicTestEmbeddingProvider, EMBEDDING_DIMENSIONS

client = TestClient(app)


def test_password_hash_and_verify() -> None:
    """Bcrypt hash should verify the original password and reject wrong ones."""
    hashed = hash_password("SuperSecret123!")
    assert hashed != "SuperSecret123!"
    assert verify_password("SuperSecret123!", hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_round_trip_preserves_tenant_claims() -> None:
    """JWT access token must preserve user_id, organization_id, and role."""
    user_id = str(uuid.uuid4())
    org_id = str(uuid.uuid4())
    token = create_access_token(subject=user_id, organization_id=org_id, role="owner")

    decoded = decode_access_token(token)
    assert decoded["sub"] == user_id
    assert decoded["org_id"] == org_id
    assert decoded["role"] == "owner"


def test_jwt_rejects_tampered_token() -> None:
    """Tampered JWTs must fail signature verification."""
    token = create_access_token(
        subject=str(uuid.uuid4()),
        organization_id=str(uuid.uuid4()),
        role="analyst",
    )
    tampered = token[:-4] + "xxxx"
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(tampered)


def test_me_requires_bearer_token() -> None:
    """Protected /api/v1/auth/me endpoint must reject unauthenticated requests."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_embedding_provider_contract() -> None:
    """Embedding provider must return normalized 384-dim vectors."""
    provider = DeterministicTestEmbeddingProvider()
    doc_vecs = provider.embed_documents(["Section 2.1 Auto-Renewal", "Section 3.1 Net 30"])
    query_vec = provider.embed_query("What is the renewal notice period?")

    assert len(doc_vecs) == 2
    assert len(doc_vecs[0]) == EMBEDDING_DIMENSIONS
    assert len(query_vec) == EMBEDDING_DIMENSIONS
    norm = math.sqrt(sum(x * x for x in query_vec))
    assert math.isclose(norm, 1.0, rel_tol=1e-5)
