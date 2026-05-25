from app.schemas.common import ChunkType
from app.services.resume_parser import ResumeParser


def test_resume_parser_extracts_sections_and_bullets() -> None:
    text = """
Skills
Python, FastAPI, SQL

Experience
- Built FastAPI services for internal tools.
- Designed SQL reports.
"""

    chunks = ResumeParser().parse(text)

    assert len(chunks) == 3
    assert chunks[0].section == "Skills"
    assert chunks[0].chunk_type == ChunkType.skill_list
    assert chunks[0].skills == ["Python", "FastAPI", "SQL"]
    assert chunks[1].section == "Experience"
    assert chunks[1].order_index == 1
    assert chunks[1].source_title == "Experience"
    assert chunks[1].metadata["parser"] == "deterministic_v1"

