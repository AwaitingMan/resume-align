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
    assert "embedding" not in report["resume_chunks"][0]
    assert {
        "order_index",
        "section",
        "source_title",
        "chunk_type",
        "metadata",
    }.issubset(report["resume_chunks"][0].keys())
