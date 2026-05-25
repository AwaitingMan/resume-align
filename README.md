# ResumeAlign MVP

ResumeAlign is an evidence-based resume-to-job-description matching MVP. The backend keeps the analysis pipeline modular so provider, storage, parser, and exporter implementations can be replaced without rewriting the API contract.

## What Is Included

- FastAPI backend with `/health` and `/analyze`
- Pydantic schemas for resume chunks, job requirements, evidence matches, rewrite suggestions, and analysis reports
- Deterministic plain-text resume parser
- LLM-backed JD parser abstraction with validated JSON output and one retry on invalid model output
- OpenAI provider hooks for JD parsing and embeddings
- Mock LLM provider, deterministic fake embedding provider, mock rewrite provider, and rule-based hallucination checker for no-key local development
- In-memory vector store interface and placeholder implementation
- Embedding-based semantic matching with configurable `top_k` and support thresholds
- Evidence-based rewrite suggestions generated only from strong or partial evidence matches
- Hallucination warnings that flag unsupported technologies, numbers, deployment claims, business outcomes, and leadership claims
- Explainable scoring service with component scores
- Stable `AnalysisReport` response including `analysis_id`
- Sample resume and job description
- Tests for parser, scoring, JD validation, matching behavior, rewrite filtering, hallucination warnings, and API response structure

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

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Environment Variables

Copy `backend/.env.example` if you want a local env file. The app runs without an API key by default:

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
MATCH_TOP_K=3
MAX_REWRITE_SUGGESTIONS=10
MATCH_STRONG_THRESHOLD=0.78
MATCH_PARTIAL_THRESHOLD=0.62
MATCH_WEAK_THRESHOLD=0.50
```

To enable OpenAI-backed JD parsing and embeddings later, install dependencies from `requirements.txt`, set `OPENAI_API_KEY`, and switch:

```text
LLM_PROVIDER=openai
EMBEDDING_PROVIDER=openai
REWRITE_PROVIDER=openai
HALLUCINATION_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
```

Do not commit `.env`; it is ignored by `.gitignore`.

Frontend environment:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

`VITE_API_BASE_URL` controls where the React app sends `/analyze` requests. `CORS_ORIGINS` controls which frontend origins FastAPI allows during local development. The default provider configuration is mock/fake/rule-based and does not require an API key.

## Run the Backend

```bash
cd backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

## Run the Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite app runs at:

```text
http://localhost:5173
```

The frontend calls `http://127.0.0.1:8000` by default. To point it elsewhere, create `frontend/.env`:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Build the Frontend

```bash
cd frontend
npm run build
```

## Run Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest
```

## Manual Demo

1. Start the backend with `uvicorn app.main:app --reload` from `backend/`.
2. Start the frontend with `npm run dev` from `frontend/`.
3. Open `http://localhost:5173`.
4. Use the sample resume and sample JD, or paste your own text.
5. Click `Analyze`.
6. Review the score, JD requirements, evidence mapping, resume chunks, rewrite suggestions, and warnings.

## Example Analyze Request

```bash
curl -X POST http://127.0.0.1:8000/analyze ^
  -H "Content-Type: application/json" ^
  -d "{\"resume_text\":\"Skills\nPython, FastAPI\n\nExperience\n- Built FastAPI APIs.\",\"job_description\":\"Required experience with Python and FastAPI. Build APIs.\"}"
```

The response is an `AnalysisReport` JSON object with `analysis_id`, job requirements, resume chunks, evidence matches, component scores, missing requirements, seniority signals, JD keywords, and rewrite suggestions. Raw embedding vectors are never returned in the API response.

## Milestone 2 Notes

Milestone 2 adds provider-backed architecture for JD parsing and embeddings:

- `JDParser` now calls an `LLMProvider`, validates JSON with Pydantic, and retries once on invalid output.
- `OpenAIProvider` and `OpenAIEmbeddingProvider` are available when configured with `OPENAI_API_KEY`.
- `MockLLMProvider` and `DeterministicFakeEmbeddingProvider` remain the defaults so local tests and `/analyze` work without external API calls.
- Semantic matching uses the configured embedding provider plus the existing `InMemoryVectorStore`.
- Rewrite generation and hallucination checking are still mock/skeleton services.

## Milestone 3 Notes

Milestone 3 adds evidence-based rewrite suggestions and hallucination warnings:

- `RewriteService` only generates suggestions for `strong` or `partial` evidence matches.
- `weak` and `missing` matches are not rewritten.
- Each `RewriteSuggestion` includes the original chunk, matched requirement ids, supporting evidence ids, unsupported claims, risk level, and review status.
- The default `MockRewriteProvider` keeps rewrites evidence-preserving and works without an API key.
- The default `RuleBasedHallucinationProvider` flags likely unsupported claims as warnings, but it does not delete suggestions.

Rewrite suggestions should not be treated as unconstrained generation. They are tied to `supporting_evidence_ids` and should preserve the candidate's original facts, tools, numbers, scope, outcomes, and leadership claims unless those facts are present in the source resume evidence.

Future LLM rewrite providers can implement `RewriteProvider`, and future hallucination checkers can implement `HallucinationProvider`. Both can be backed by OpenAI or a local LLM while keeping the route handlers and `AnalysisReport` contract stable.

## Milestone 4 Notes

Milestone 4 adds a React + TypeScript/Vite single-page UI:

- Resume and job description text inputs with sample content.
- `/analyze` API client with configurable `VITE_API_BASE_URL`.
- Match score and component score display.
- JD requirements, missing requirements, evidence mappings, and resume chunks.
- Rewrite suggestion review with local Accept/Reject status.
- Unsupported-claim and high-risk warning display.
- Collapsible raw JSON debug output.

The frontend presents the core ResumeAlign flow without turning the product into a black-box rewrite tool: the user can see parsed JD requirements, matched resume evidence, generated suggestions, and hallucination warnings together.

Not implemented in Milestone 4:

- User login or accounts.
- PostgreSQL or persistent database storage.
- pgvector.
- PDF/DOCX parsing.
- DOCX/PDF export.
- Real OpenAI API calls by default.
- Historical version management or deployment.

## Milestone 5 Notes

Milestone 5 adds the Markdown export loop:

- Accept or reject rewrite suggestions in the frontend.
- Export accepted suggestions to Markdown.
- Optionally export all suggestions for review.
- Preview the generated Markdown in the page.
- Copy the Markdown to the clipboard.
- Download the Markdown as `resumealign_export.md`.

The backend endpoint is `POST /export/markdown`.

Request:

```json
{
  "rewrite_suggestions": [],
  "include_all": false
}
```

Response:

```json
{
  "markdown": "# Tailored Resume Suggestions\n..."
}
```

By default, only suggestions with `status: "accepted"` are exported. When `include_all` is `true`, pending, accepted, and rejected suggestions are included. The export includes original text, rewritten text, matched requirement ids, supporting evidence ids, risk level, status, and unsupported claims. DOCX/PDF export is not implemented yet.

## Extension Path

- OpenAI: set the provider environment variables to `openai` to use OpenAI-backed JD parsing, embeddings, rewrite, and hallucination checking while keeping route handlers unchanged.
- PostgreSQL: add a database-backed `AnalysisStore` implementation behind the existing storage boundary.
- pgvector: add a `PgVectorStore` implementing the `VectorStore` protocol used by `MatchingService`.
- PDF/DOCX parsing: add parser adapters before `ResumeParser`, converting uploaded files into normalized text and metadata.
- DOCX/PDF export: add exporter classes alongside `MarkdownExportService` without changing the analysis pipeline.
