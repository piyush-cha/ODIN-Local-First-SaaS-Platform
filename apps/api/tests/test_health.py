"""Tests for the v1 health-check endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_ok() -> None:
    """Verify /api/v1/health responds with 200 OK and expected metadata."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "ODIN Contract Intelligence"
    assert "version" in payload
    assert "environment" in payload
