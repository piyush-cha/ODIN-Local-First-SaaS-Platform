# ODIN — Multi-Agent Contract Intelligence System for Risk Foresight

Local-first, privacy-focused multi-agent contract analysis and risk foresight MVP built with **FastAPI**, **LangGraph**, **PostgreSQL + pgvector**, **Ollama (`qwen2.5:3b`)**, **FastEmbed (`BAAI/bge-small-en-v1.5`)**, and **Next.js**.

## Quickstart (Windows PowerShell)

1. **Start PostgreSQL + `pgvector`**:
   ```powershell
   docker compose -f infra/docker-compose.yml up -d
   ```
2. **Apply Database Migrations**:
   ```powershell
   Push-Location apps/api
   .\.venv\Scripts\alembic.exe upgrade head
   Pop-Location
   ```
3. **Start Backend API (`http://127.0.0.1:8000`)**:
   ```powershell
   Push-Location apps/api
   .\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
   Pop-Location
   ```
4. **Start Frontend Dashboard (`http://localhost:3000`)**:
   ```powershell
   Push-Location apps/web
   npm run dev
   Pop-Location
   ```

## Running Tests & Evaluation
```powershell
Push-Location apps/api
.\.venv\Scripts\pytest.exe -v
Pop-Location

.\apps\api\.venv\Scripts\python.exe scripts/evaluate.py
```

*Disclaimer: ODIN provides AI-assisted contract decision support only and does not constitute legal advice.*
