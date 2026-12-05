# ODIN Architecture

ODIN is a **local-first modular monolith** built for autonomous multi-agent contract intelligence and risk foresight.

## 1. High-Level Components
- **Frontend (`apps/web`)**: Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS. Implements the Norse pixel-art Six-Agent Council UI, contract management, document upload, risk heatmap, Norns timeline view, cited Q&A, Heimdall event monitor, and human approval gates.
- **Backend (`apps/api`)**: Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async `asyncpg`) + Alembic.
- **Database (`infra/docker-compose.yml`)**: PostgreSQL 16 with `pgvector` (`Vector(384)`) + GIN-indexed `tsvector` for hybrid semantic + full-text retrieval.
- **Local AI Stack (Sized for 4 GB VRAM RTX 3050)**:
  - **LLM**: `Ollama` running `qwen2.5:3b` (~1.9 GB weights, ~2.3 GB VRAM).
  - **Embeddings**: `FastEmbed` running `BAAI/bge-small-en-v1.5` (384 dimensions) on CPU.
- **Storage**: `StorageBackend` abstraction (`LocalStorageBackend` in `storage/` now, swappable to S3-compatible object storage).

## 2. Six-Agent LangGraph Workflow (`apps/api/app/workflows/contract_analysis.py`)
1. **Odin (`odin.py`)**: Plans analysis stages and synthesizes the final executive summary.
2. **Thor (`thor.py`)**: Extracts structured clauses, parties, dates, and obligations with verified `chunk_id` citations (bounded retry on parse failure).
3. **Norns (`norns.py`, `norns_tools.py`)**: Computes term end dates, non-renewal notice deadlines, and worst-case late-fee exposure using deterministic Python math.
4. **Loki (`loki.py`)**: Adversarial reviewer surfacing hidden liabilities, low liability caps, auto-renewal traps, and missing protections.
5. **Tyr (`tyr.py`)**: Arbitrates findings by evidence quality, assigns `Critical` / `High` / `Medium` / `Low` severity, and creates human `Approval` gates for `High` and `Critical` risks.
6. **Heimdall (`heimdall.py`)**: Maps incoming external events to relevant contract clauses via `HybridRetriever`.
