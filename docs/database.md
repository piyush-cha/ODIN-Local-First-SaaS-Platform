# ODIN Database Design

ODIN uses **PostgreSQL 16 + `pgvector`** managed via **Alembic** (`apps/api/alembic/`).

## Multi-Tenant Isolation
Every organization-owned table inherits `TenantMixin` (`organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`), indexed and enforced in `ContractRepository` and API dependencies (`get_current_tenant`).

## Core Entities (16 Tables)
1. **Tenancy**: `organizations`, `users`, `memberships`
2. **Contracts & Documents**: `contracts`, `documents`, `document_chunks` (`embedding Vector(384)`, `content_tsv TSVECTOR` with GIN index)
3. **Extracted Intelligence**: `clauses`, `obligations`, `timeline_items`, `risk_findings`, `events`, `evidence`
4. **Agent Governance & Audit**: `agent_runs`, `agent_messages`, `approvals`, `audit_logs`
