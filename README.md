# ResumeAlign MVP

ResumeAlign is an evidence-based resume-to-job-description matching MVP. This first milestone creates the backend API contract and core pipeline skeleton without calling OpenAI or any external LLM API.

## What Milestone 1 Includes

- FastAPI backend with `/health` and `/analyze`
- Pydantic schemas for resume chunks, job requirements, evidence matches, rewrite suggestions, and analysis reports
- Deterministic plain-text resume parser
- Mock JD parser, embedding provider, rewrite service, and hallucination checker
- In-memory vector store interface and placeholder implementation
- Explainable scoring service with component scores
- Stable `AnalysisReport` response including `analysis_id`
- Sample resume and job description
- Minimal tests for parser, scoring, and API response structure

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

## Run the Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

## Run Tests

```bash
cd backend
pytest
```

## Example Analyze Request

```bash
curl -X POST http://127.0.0.1:8000/analyze ^
  -H "Content-Type: application/json" ^
  -d "{\"resume_text\":\"Skills\nPython, FastAPI\n\nExperience\n- Built FastAPI APIs.\",\"job_description\":\"Required experience with Python and FastAPI. Build APIs.\"}"
```

## Extension Path

- OpenAI: replace `MockEmbeddingProvider` and the mock parser/rewrite/checker services with provider-backed implementations while keeping route handlers unchanged.
- PostgreSQL: add a database-backed `AnalysisStore` implementation behind the existing storage boundary.
- pgvector: add a `PgVectorStore` implementing the `VectorStore` protocol used by `MatchingService`.
- PDF/DOCX parsing: add parser adapters before `ResumeParser`, converting uploaded files into normalized text and metadata.
- DOCX/PDF export: add exporter classes alongside `MarkdownExportService` without changing the analysis pipeline.

