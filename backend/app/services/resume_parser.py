from __future__ import annotations

from typing import List

from app.schemas.common import ChunkType
from app.schemas.resume import ResumeChunk
from app.utils.ids import new_id
from app.utils.text import detect_section, is_bullet_line, normalize_space, split_keywords, strip_bullet_marker


class ResumeParser:
    def parse(self, resume_text: str) -> List[ResumeChunk]:
        chunks: List[ResumeChunk] = []
        current_section = "Unknown"
        current_title = "Resume"
        paragraph_buffer: List[str] = []

        def flush_paragraph(line_number: int) -> None:
            nonlocal paragraph_buffer
            text = normalize_space(" ".join(paragraph_buffer))
            if not text:
                paragraph_buffer = []
                return
            chunks.append(
                ResumeChunk(
                    id=new_id("chunk"),
                    order_index=len(chunks),
                    section=current_section,
                    source_title=current_title,
                    chunk_type=ChunkType.paragraph,
                    text=text,
                    skills=_extract_skills(current_section, text),
                    metadata={"line_number": line_number, "parser": "deterministic_v1"},
                )
            )
            paragraph_buffer = []

        lines = resume_text.splitlines()
        for line_number, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()
            if not line:
                flush_paragraph(line_number)
                continue

            detected_section = detect_section(line)
            if detected_section:
                flush_paragraph(line_number)
                current_section = detected_section
                current_title = detected_section
                continue

            if is_bullet_line(raw_line):
                flush_paragraph(line_number)
                text = strip_bullet_marker(raw_line)
                chunks.append(
                    ResumeChunk(
                        id=new_id("chunk"),
                        order_index=len(chunks),
                        section=current_section,
                        source_title=current_title,
                        chunk_type=ChunkType.bullet,
                        text=text,
                        skills=_extract_skills(current_section, text),
                        metadata={
                            "line_number": line_number,
                            "raw_line": raw_line,
                            "parser": "deterministic_v1",
                        },
                    )
                )
                continue

            if current_section == "Skills" and ("," in line or ";" in line or "|" in line):
                flush_paragraph(line_number)
                chunks.append(
                    ResumeChunk(
                        id=new_id("chunk"),
                        order_index=len(chunks),
                        section=current_section,
                        source_title=current_title,
                        chunk_type=ChunkType.skill_list,
                        text=line,
                        skills=split_keywords(line),
                        metadata={"line_number": line_number, "parser": "deterministic_v1"},
                    )
                )
                continue

            if _looks_like_source_title(line):
                flush_paragraph(line_number)
                current_title = line
                continue

            paragraph_buffer.append(line)

        flush_paragraph(len(lines) + 1)
        return chunks


def _looks_like_source_title(line: str) -> bool:
    if len(line) > 90 or line.endswith("."):
        return False
    return any(marker in line.lower() for marker in ["engineer", "developer", "analyst", "manager", "intern", "university"])


def _extract_skills(section: str, text: str) -> List[str]:
    if section == "Skills":
        return split_keywords(text)
    known_skills = [
        "Python",
        "FastAPI",
        "React",
        "TypeScript",
        "JavaScript",
        "SQL",
        "PostgreSQL",
        "Docker",
        "AWS",
        "CI/CD",
        "Machine Learning",
        "Data Analysis",
        "API",
    ]
    lower_text = text.lower()
    return [skill for skill in known_skills if skill.lower() in lower_text]
