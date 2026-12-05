# ODIN AI — Multi-Agent Contract Intelligence System for Risk Foresight

![ODIN AI Norse Pixel-Fantasy Interface](apps/web/public/images/reference-hero.jpg)

**ODIN** is a local-first, privacy-focused, multi-tenant SaaS MVP for autonomous contract intelligence and risk foresight. Instead of behaving like a single generic chatbot, ODIN coordinates **six specialized AI agents** through a controlled **LangGraph** state machine to extract clauses, compute deterministic deadlines, uncover hidden risks, monitor external events, and require human approval on high-impact decisions — with **exact page and clause citations** backed by **PostgreSQL + `pgvector`**.

---

## The Six-Agent Council

| Agent | Character | Role | Core Responsibility |
|---|---|---|---|
| **Odin** | <img src="apps/web/public/images/agents/odin.png" width="64" alt="Odin" /> | Orchestrate & Synthesize | Central LangGraph orchestrator planning analysis stages, coordinating agents, and synthesizing the executive report. |
| **Thor** | <img src="apps/web/public/images/agents/thor.png" width="64" alt="Thor" /> | Extract & Analyze | Extracts parties, clauses, payment terms, obligations, penalties, and dates with verified `chunk_id` citations. |
| **Norns** | <img src="apps/web/public/images/agents/norns.png" width="64" alt="Norns" /> | Timeline & Obligations | Computes renewal notice cutoffs, term end dates, and worst-case exposure using deterministic Python date math. |
| **Loki** | <img src="apps/web/public/images/agents/loki.png" width="64" alt="Loki" /> | Challenge & Find Risks | Adversarial reviewer hunting low liability caps, auto-renewal traps, ambiguities, and missing protections. |
| **Heimdall** | <img src="apps/web/public/images/agents/heimdall.png" width="64" alt="Heimdall" /> | Monitor Events | Maps incoming external events or operational updates to affected contract clauses and generates evidence-backed alerts. |
| **Tyr** | <img src="apps/web/public/images/agents/tyr.png" width="64" alt="Tyr" /> | Arbitrate & Recommend | Arbitrates findings by evidence quality, scores risk (`Critical`–`Low`), and triggers human `Approval` gates. |

---

## Architecture & Tech Stack

- **Frontend (`apps/web`)**: Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS — Norse pixel-art SaaS dashboard (`Pixelify Sans` / `Silkscreen`, stepped pixel panels, risk heatmap, Norns timeline view, cited Q&A, Heimdall event monitor, and approval gates).
- **Backend (`apps/api`)**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async `asyncpg`), Alembic, LangGraph.
- **Database (`infra/`)**: PostgreSQL 16 + `pgvector` (`Vector(384)`) + GIN-indexed `tsvector` across 16 multi-tenant tables (`organizations`, `users`, `memberships`, `contracts`, `documents`, `document_chunks`, `clauses`, `obligations`, `timeline_items`, `risk_findings`, `events`, `evidence`, `agent_runs`, `agent_messages`, `approvals`, `audit_logs`).
- **Local AI Stack**:
  - **LLM**: Ollama (`qwen2.5:3b`, sized for 4 GB VRAM GPUs)
  - **Embeddings**: FastEmbed (`BAAI/bge-small-en-v1.5`, 384-dim on CPU)
  - **Hybrid Retrieval**: `pgvector` cosine similarity + PostgreSQL Full-Text Search merged via **Reciprocal Rank Fusion (RRF)**.
- **Document Parsing**: `PyMuPDF` (page-preserving PDF), `python-docx` (DOCX), and clause-aware chunking.

---

## Security & Grounding Controls

- **Prompt-Injection Defense**: Uploaded contract text is wrapped in `<untrusted_contract_excerpt>` XML tags with HTML escaping and treated strictly as passive data.
- **Zero-Fabrication Citation Guard**: All Q&A answers and agent findings validate `chunk_id`s against retrieved/ingested database chunks and refuse when evidence is insufficient.
- **Multi-Tenant Isolation**: JWT auth carries `sub`, `org_id`, and `role`; all repository queries enforce `organization_id` scoping.
- **Human-in-the-Loop Approvals**: High and Critical risks create `Approval` records requiring explicit human sign-off logged to `audit_logs`.

---

## Quickstart (Windows PowerShell)

### Option 1: Full Local Docker Stack
Ensure **Ollama** is running locally with `qwen2.5:3b` pulled (`ollama pull qwen2.5:3b`), then run:

```powershell
# Start PostgreSQL + pgvector, FastAPI, and Next.js
docker compose -f infra/docker-compose.yml up --build -d

# Check status
docker compose -f infra/docker-compose.yml ps
```

- **Dashboard**: `http://localhost:3000`
- **API Docs**: `http://127.0.0.1:8000/docs`
- **Stop Stack**: `docker compose -f infra/docker-compose.yml down`

### Option 2: Local Development Mode
```powershell
# 1. Start PostgreSQL + pgvector
docker compose -f infra/docker-compose.yml up -d postgres

# 2. Apply migrations & start FastAPI backend
Push-Location apps/api
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
Pop-Location

# 3. Start Next.js frontend (in a second terminal)
Push-Location apps/web
npm run dev
Pop-Location
```

---

## Tests & Evaluation

```powershell
# Run all 25 automated backend & integration tests
Push-Location apps/api
.\.venv\Scripts\pytest.exe -v
Pop-Location

# Run the RAG & Norns evaluation benchmark
.\apps\api\.venv\Scripts\python.exe scripts/evaluate.py
```

See [docs/architecture.md](docs/architecture.md), [docs/database.md](docs/database.md), and [docs/threat-model.md](docs/threat-model.md) for deeper technical details.

---

*Disclaimer: ODIN provides AI-assisted contract decision support only and does not constitute or replace qualified legal advice.*
