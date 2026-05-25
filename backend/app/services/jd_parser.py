from __future__ import annotations

import re
from typing import List, Optional

from app.schemas.common import Importance, RequirementCategory
from app.schemas.job import JDAnalysis, JobRequirement


class JDParser:
    """Deterministic placeholder for a future LLM-backed JD parser."""

    SKILL_KEYWORDS = [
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

    def parse(self, job_description: str) -> JDAnalysis:
        text = job_description.strip()
        requirements: List[JobRequirement] = []

        for skill in self._find_skills(text):
            category = self._skill_category(text, skill)
            requirements.append(
                JobRequirement(
                    id=f"req_skill_{len(requirements) + 1}",
                    category=category,
                    text=f"Experience with {skill}",
                    keywords=[skill],
                    importance=Importance.high if category == RequirementCategory.required_skill else Importance.medium,
                )
            )

        for responsibility in self._find_responsibilities(text):
            requirements.append(
                JobRequirement(
                    id=f"req_resp_{len(requirements) + 1}",
                    category=RequirementCategory.responsibility,
                    text=responsibility,
                    keywords=[],
                    importance=Importance.medium,
                )
            )

        if not requirements:
            requirements = self._fallback_requirements()

        keywords = sorted({keyword for requirement in requirements for keyword in requirement.keywords})
        return JDAnalysis(
            requirements=requirements,
            seniority_level=self._detect_seniority(text),
            keywords=keywords,
        )

    def _find_skills(self, text: str) -> List[str]:
        lower_text = text.lower()
        return [skill for skill in self.SKILL_KEYWORDS if skill.lower() in lower_text]

    def _skill_category(self, text: str, skill: str) -> RequirementCategory:
        lower_text = text.lower()
        preferred_index = min(
            [idx for idx in [lower_text.find("preferred"), lower_text.find("nice to have")] if idx >= 0],
            default=-1,
        )
        skill_index = lower_text.find(skill.lower())
        if preferred_index >= 0 and skill_index >= preferred_index:
            return RequirementCategory.preferred_skill
        return RequirementCategory.required_skill

    def _find_responsibilities(self, text: str) -> List[str]:
        candidates = re.split(r"[\n.;]+", text)
        responsibilities = []
        for candidate in candidates:
            cleaned = candidate.strip(" -\t")
            if not cleaned:
                continue
            if re.search(r"\b(build|develop|design|implement|collaborate|maintain|optimize)\b", cleaned, re.I):
                responsibilities.append(cleaned)
            if len(responsibilities) >= 3:
                break
        return responsibilities

    def _detect_seniority(self, text: str) -> Optional[str]:
        lower_text = text.lower()
        for level in ["senior", "staff", "principal", "mid-level", "junior", "entry-level"]:
            if level in lower_text:
                return level
        return None

    def _fallback_requirements(self) -> List[JobRequirement]:
        return [
            JobRequirement(
                id="req_skill_1",
                category=RequirementCategory.required_skill,
                text="Experience applying relevant technical skills to business problems",
                keywords=["technical skills"],
                importance=Importance.high,
            ),
            JobRequirement(
                id="req_resp_2",
                category=RequirementCategory.responsibility,
                text="Communicate project outcomes clearly",
                keywords=["communication"],
                importance=Importance.medium,
            ),
        ]
