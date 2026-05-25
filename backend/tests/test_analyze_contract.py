from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_analyze_response_structure() -> None:
    response = client.post(
        "/analyze",
        json={
            "resume_text": "Skills\nPython, FastAPI\n\nExperience\n- Built FastAPI APIs.",
            "job_description": "Required experience with Python and FastAPI. Build APIs.",
        },
    )

    assert response.status_code == 200
    report = response.json()

    assert report["analysis_id"].startswith("analysis_")
    assert isinstance(report["overall_score"], int)
    assert "component_scores" in report
    assert "seniority_signals" in report
    assert "job_keywords" in report
    assert report["job_requirements"]
    assert report["resume_chunks"]
    assert report["matches"]
    assert "rewrite_suggestions" in report
    assert isinstance(report["rewrite_suggestions"], list)
    assert report["rewrite_suggestions"]
    if report["rewrite_suggestions"]:
        suggestion = report["rewrite_suggestions"][0]
        assert {
            "original_chunk_id",
            "matched_requirement_ids",
            "original_text",
            "rewritten_text",
            "supporting_evidence_ids",
            "unsupported_claims",
            "risk_level",
            "status",
        }.issubset(suggestion.keys())
    assert "embedding" not in report["resume_chunks"][0]
    assert {
        "order_index",
        "section",
        "source_title",
        "chunk_type",
        "metadata",
    }.issubset(report["resume_chunks"][0].keys())
