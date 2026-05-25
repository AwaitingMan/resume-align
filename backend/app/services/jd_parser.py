from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field, ValidationError

from app.schemas.common import Importance, RequirementCategory
from app.schemas.job import JDAnalysis, JobRequirement
from app.services.errors import JDParseError
from app.services.llm_service import LLMProvider


class JDParser:
    """LLM-backed JD parser with Pydantic validation and one retry on bad JSON."""

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    def parse(self, job_description: str) -> JDAnalysis:
        prompt = _build_jd_prompt(job_description)
        schema = JDParserLLMOutput.model_json_schema()
        last_error = ""

        for attempt in range(2):
            raw_response = self.llm_provider.generate_json(prompt=prompt, schema=schema)
            try:
                parsed = JDParserLLMOutput.model_validate_json(raw_response)
                return self._to_jd_analysis(parsed)
            except ValidationError as exc:
                last_error = str(exc)
                prompt = _build_jd_prompt(
                    job_description,
                    retry_instruction="Previous output was invalid JSON or failed schema validation. Return only valid JSON.",
                )

        raise JDParseError(
            "Unable to parse job description into validated structured JSON.",
            details={"validation_error": last_error},
        )

    def _to_jd_analysis(self, parsed: "JDParserLLMOutput") -> JDAnalysis:
        requirements: List[JobRequirement] = []

        for skill in parsed.required_skills:
            requirements.append(
                JobRequirement(
                    id=f"req_required_skill_{len(requirements) + 1}",
                    category=RequirementCategory.required_skill,
                    text=f"Experience with {skill}",
                    keywords=[skill],
                    importance=Importance.high,
                )
            )

        for skill in parsed.preferred_skills:
            requirements.append(
                JobRequirement(
                    id=f"req_preferred_skill_{len(requirements) + 1}",
                    category=RequirementCategory.preferred_skill,
                    text=f"Experience with {skill}",
                    keywords=[skill],
                    importance=Importance.medium,
                )
            )

        for responsibility in parsed.responsibilities:
            requirements.append(
                JobRequirement(
                    id=f"req_responsibility_{len(requirements) + 1}",
                    category=RequirementCategory.responsibility,
                    text=responsibility,
                    keywords=[],
                    importance=Importance.medium,
                )
            )

        return JDAnalysis(
            requirements=requirements,
            seniority_level=parsed.seniority_signals[0] if parsed.seniority_signals else None,
            seniority_signals=parsed.seniority_signals,
            keywords=parsed.keywords,
        )


class JDParserLLMOutput(BaseModel):
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    seniority_signals: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)


def _build_jd_prompt(job_description: str, retry_instruction: str = "") -> str:
    retry_block = f"\n{retry_instruction}\n" if retry_instruction else ""
    return f"""
Extract structured requirements from this job description.
Return only JSON matching the provided schema.

Rules:
- required_skills: concrete must-have technical or domain skills.
- preferred_skills: nice-to-have skills.
- responsibilities: action-oriented job duties.
- seniority_signals: words or phrases indicating seniority, years, level, or scope.
- keywords: important ATS-style keywords from the JD.
- Do not invent requirements that are not present in the JD.
{retry_block}
Job description:
{job_description}
""".strip()

