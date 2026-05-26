# ResumeAlign MVP

ResumeAlign is an evidence-based resume-to-job-description matching system. It is intentionally not a black-box GPT resume generator: the app parses a job description into structured requirements, maps those requirements to evidence from the original resume, generates rewrite suggestions only from supported evidence, flags unsupported claims, and exports accepted suggestions as Markdown.

The MVP is designed to stay modular so future OpenAI, PostgreSQL, pgvector, PDF/DOCX parsing, and DOCX/PDF export work can be added without rewriting the core flow.

## Current Features

- FastAPI backend with `/health`, `/analyze`, and `/export/markdown`.
- React + TypeScript/Vite single-page frontend.
- Plain-text resume parsing into sections and chunks.
- JD parsing through a provider interface, with mock provider enabled by default.
- Deterministic fake embeddings plus keyword fallback for no-key local matching.
- In-memory vector search interface.
- Explainable component scoring.
- Evidence matches with `strong`, `partial`, `weak`, and `missing` support levels.
- Evidence-based rewrite suggestions for strong/partial matches.
- Rule-based hallucination warnings for unsupported technologies, numbers, deployment, business results, or leadership claims.
- Local Accept/Reject review state in the frontend.
- Markdown preview, copy, and download for accepted suggestions.
- Backend tests that do not call external APIs.

## Architecture

```text
Resume text + Job description
  -> ResumeParser
  -> JDParser provider
  -> EmbeddingProvider
  -> MatchingService + VectorStore
  -> ScoringService
  -> RewriteProvider
  -> HallucinationProvider
  -> AnalysisReport
  -> MarkdownExportService
```

The route handlers are thin. Business logic lives in backend services, and provider/storage boundaries are replaceable.

## Project Structure

```text
backend/
  app/
    api/
    schemas/
    services/
    storage/
    utils/
  examples/
  tests/
frontend/
  index.html
  package.json
  vite.config.ts
  src/
    api/
    components/
    types/
```

## Environment

The project runs without an API key by default.

Backend defaults:

```text
APP_ENV=local
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
LLM_PROVIDER=mock
EMBEDDING_PROVIDER=fake
REWRITE_PROVIDER=mock
HALLUCINATION_PROVIDER=rule_based
OPENAI_API_KEY=
OPENAI_LLM_MODEL=gpt-4.1-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
ENABLE_KEYWORD_FALLBACK=true
MATCH_TOP_K=3
MAX_REWRITE_SUGGESTIONS=10
MATCH_STRONG_THRESHOLD=0.78
MATCH_PARTIAL_THRESHOLD=0.62
MATCH_WEAK_THRESHOLD=0.50
```

Frontend default:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Copy `backend/.env.example` or `frontend/.env.example` only if you need local overrides. Do not commit `.env` files.

## Backend Setup

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URLs:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## Tests and Build

Backend tests:

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest
```

Frontend build:

```bash
cd frontend
npm run build
```

## Manual Demo

1. Start the backend from `backend/` with `uvicorn app.main:app --reload`.
2. Start the frontend from `frontend/` with `npm run dev`.
3. Open `http://localhost:5173`.
4. Use the sample resume and sample JD.
5. Click `Analyze`.
6. Review the overall score, component scores, JD requirements, missing requirements, evidence mapping, resume chunks, rewrite suggestions, and warnings.
7. Accept one or more rewrite suggestions.
8. Click `Export Accepted`.
9. Preview the Markdown, copy it, or download `resumealign_export.md`.

## API Summary

`POST /analyze`

Request:

```json
{
  "resume_text": "...",
  "job_description": "..."
}
```

Response: `AnalysisReport` with `analysis_id`, component scores, requirements, chunks, matches, missing requirements, rewrite suggestions, and warning metadata. Raw embeddings are not returned.

`POST /export/markdown`

Request:

```json
{
  "rewrite_suggestions": [],
  "job_requirements": [],
  "resume_chunks": [],
  "include_all": false
}
```

Response:

```json
{
  "markdown": "# Tailored Resume Suggestions\n..."
}
```

By default, Markdown export includes only suggestions with `status: "accepted"`. `include_all: true` exports accepted, pending, and rejected suggestions for review. When `job_requirements` and `resume_chunks` are provided, export output prefers matched requirement text and supporting evidence text instead of raw ids. If lookup data is missing, it falls back to the original requirement or chunk id for compatibility.

## What Is Not Implemented Yet

- Real OpenAI calls enabled by default.
- User login or accounts.
- PostgreSQL or persistent database storage.
- pgvector.
- PDF/DOCX resume upload or parsing.
- DOCX/PDF export.
- Historical version management.
- Production deployment.

## Future Extension Path

- OpenAI provider: set provider env vars to `openai`, configure `OPENAI_API_KEY`, and replace mock/fake behavior through existing provider interfaces.
- PostgreSQL: add a database-backed `AnalysisStore`.
- pgvector: add a `PgVectorStore` implementing the existing `VectorStore` protocol.
- PDF/DOCX parsing: add file parser adapters before `ResumeParser`.
- DOCX/PDF export: add exporter classes alongside `MarkdownExportService`.
- Local LLM/embedding models: implement `LLMProvider`, `EmbeddingProvider`, `RewriteProvider`, or `HallucinationProvider`.

## Troubleshooting

- Backend not running: start FastAPI with `uvicorn app.main:app --reload`, then check `http://127.0.0.1:8000/health`.
- CORS error: confirm the frontend origin is included in `CORS_ORIGINS`.
- Frontend cannot reach backend: check `VITE_API_BASE_URL` and make sure it points to `http://127.0.0.1:8000`.
- `npm` not found: install Node.js, then reopen your terminal.
- No rewrite suggestions generated: the rewrite stage only runs for strong or partial evidence matches. Check evidence mapping support levels and keyword overlap.
- No accepted suggestions to export: accept at least one suggestion or use `Export All`.
