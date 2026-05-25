from __future__ import annotations

from typing import Any, Dict, List, Protocol

from pydantic import BaseModel, Field, ValidationError

from app.schemas.job import JobRequirement
from app.services.llm_service import LLMProvider


class RewriteProvider(Protocol):
    def rewrite(
        self,
        original_text: str,
        matched_requirements: List[JobRequirement],
        supporting_evidence: List[str],
    ) -> str:
        ...


class MockRewriteProvider:
    """Evidence-preserving rewrite provider for local development and tests."""

    def rewrite(
        self,
        original_text: str,
        matched_requirements: List[JobRequirement],
        supporting_evidence: List[str],
    ) -> str:
        return original_text.strip()


class OpenAIRewriteProvider:
    """LLM-backed rewrite provider using the configured LLMProvider abstraction."""

    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    def rewrite(
        self,
        original_text: str,
        matched_requirements: List[JobRequirement],
        supporting_evidence: List[str],
    ) -> str:
        prompt = _build_rewrite_prompt(original_text, matched_requirements, supporting_evidence)
        raw_response = self.llm_provider.generate_json(
            prompt=prompt,
            schema=RewriteProviderOutput.model_json_schema(),
        )
        try:
            parsed = RewriteProviderOutput.model_validate_json(raw_response)
        except ValidationError:
            return original_text.strip()
        return parsed.rewritten_text.strip() or original_text.strip()


class RewriteProviderOutput(BaseModel):
    rewritten_text: str = Field(min_length=1)


def build_rewrite_provider(provider_name: str, llm_provider: LLMProvider) -> RewriteProvider:
    if provider_name == "openai":
        return OpenAIRewriteProvider(llm_provider=llm_provider)
    return MockRewriteProvider()


def _build_rewrite_prompt(
    original_text: str,
    matched_requirements: List[JobRequirement],
    supporting_evidence: List[str],
) -> str:
    requirement_text = "\n".join(f"- {requirement.text}" for requirement in matched_requirements)
    evidence_text = "\n".join(f"- {evidence}" for evidence in supporting_evidence)
    return f"""
Rewrite one resume bullet so it is clearer and aligned to the matched job requirements.
Return only JSON with a rewritten_text field.

Hard constraints:
- Use only facts supported by the original resume text and supporting evidence.
- Do not add tools, technologies, metrics, numbers, scale, deployment, production, business outcomes, or leadership claims unless they are explicit in the evidence.
- Preserve the candidate's original scope and meaning.

Original resume text:
{original_text}

Matched job requirements:
{requirement_text}

Supporting evidence:
{evidence_text}
""".strip()

