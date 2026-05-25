from __future__ import annotations

import re
from typing import List, Optional


SECTION_ALIASES = {
    "summary": "Summary",
    "profile": "Summary",
    "experience": "Experience",
    "work experience": "Experience",
    "professional experience": "Experience",
    "projects": "Projects",
    "project": "Projects",
    "skills": "Skills",
    "technical skills": "Skills",
    "education": "Education",
    "certifications": "Certifications",
}


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def strip_bullet_marker(line: str) -> str:
    return re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line).strip()


def detect_section(line: str) -> Optional[str]:
    candidate = normalize_space(line).strip(":").lower()
    return SECTION_ALIASES.get(candidate)


def is_bullet_line(line: str) -> bool:
    return bool(re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", line))


def split_keywords(text: str) -> List[str]:
    parts = re.split(r"[,;|/]", text)
    return [normalize_space(part) for part in parts if normalize_space(part)]
