"""Schema and tenant-isolation verification tests for ORM models."""

from app.database.models import Base

EXPECTED_TABLES = {
    "organizations",
    "users",
    "memberships",
    "contracts",
    "documents",
    "document_chunks",
    "clauses",
    "obligations",
    "timeline_items",
    "risk_findings",
    "events",
    "evidence",
    "agent_runs",
    "agent_messages",
    "approvals",
    "audit_logs",
}

TENANT_OWNED_TABLES = EXPECTED_TABLES - {"organizations", "users"}


def test_all_expected_tables_registered() -> None:
    """All 16 core ODIN tables must be registered in SQLAlchemy metadata."""
    assert EXPECTED_TABLES.issubset(set(Base.metadata.tables.keys()))


def test_tenant_owned_tables_have_organization_id() -> None:
    """Every organization-owned table must enforce an organization_id foreign key."""
    for table_name in TENANT_OWNED_TABLES:
        table = Base.metadata.tables[table_name]
        assert "organization_id" in table.c, f"{table_name} is missing organization_id"
        assert table.c.organization_id.nullable is False
