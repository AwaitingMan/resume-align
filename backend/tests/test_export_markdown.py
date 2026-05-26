from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _suggestion(status: str, unsupported_claims: list[str] | None = None) -> dict:
    return {
        "original_chunk_id": f"chunk_{status}",
        "matched_requirement_ids": ["req_1"],
        "original_text": f"Original {status} bullet.",
        "rewritten_text": f"Rewritten {status} bullet.",
        "supporting_evidence_ids": [f"chunk_{status}"],
        "unsupported_claims": unsupported_claims or [],
        "risk_level": "high" if unsupported_claims else "low",
        "status": status,
    }


def test_export_markdown_exports_accepted_suggestions() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [
                _suggestion("accepted"),
            ]
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "# Tailored Resume Suggestions" in markdown
    assert "Original accepted bullet." in markdown
    assert "Rewritten accepted bullet." in markdown
    assert "- req_1" in markdown
    assert "- chunk_accepted" in markdown
    assert "- Risk level: low" in markdown
    assert "- None" in markdown


def test_export_markdown_prefers_matched_requirement_text() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [_suggestion("accepted")],
            "job_requirements": [
                {
                    "id": "req_1",
                    "category": "required_skill",
                    "text": "Experience with Python and FastAPI",
                    "keywords": ["Python", "FastAPI"],
                    "importance": "high",
                }
            ],
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "- Experience with Python and FastAPI" in markdown
    assert "- req_1" not in markdown


def test_export_markdown_prefers_supporting_evidence_text() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [_suggestion("accepted")],
            "resume_chunks": [
                {
                    "id": "chunk_accepted",
                    "order_index": 0,
                    "section": "Experience",
                    "source_title": "Engineer",
                    "chunk_type": "bullet",
                    "text": "Built Python and FastAPI services for internal workflow automation.",
                    "skills": ["Python", "FastAPI"],
                    "metadata": {},
                }
            ],
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "- Built Python and FastAPI services for internal workflow automation." in markdown
    assert "- chunk_accepted" not in markdown


def test_export_markdown_falls_back_to_ids_without_lookup_data() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [_suggestion("accepted")],
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "- req_1" in markdown
    assert "- chunk_accepted" in markdown


def test_export_markdown_skips_rejected_by_default() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [
                _suggestion("accepted"),
                _suggestion("rejected"),
            ]
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "Rewritten accepted bullet." in markdown
    assert "Rewritten rejected bullet." not in markdown


def test_export_markdown_include_all_exports_all_suggestions() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "include_all": True,
            "rewrite_suggestions": [
                _suggestion("accepted"),
                _suggestion("pending"),
                _suggestion("rejected"),
            ],
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "Rewritten accepted bullet." in markdown
    assert "Rewritten pending bullet." in markdown
    assert "Rewritten rejected bullet." in markdown


def test_export_markdown_includes_unsupported_claims() -> None:
    response = client.post(
        "/export/markdown",
        json={
            "rewrite_suggestions": [
                _suggestion("accepted", unsupported_claims=["Introduced unsupported technology: AWS"]),
            ]
        },
    )

    assert response.status_code == 200
    markdown = response.json()["markdown"]
    assert "Introduced unsupported technology: AWS" in markdown
    assert "- Risk level: high" in markdown
