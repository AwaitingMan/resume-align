from __future__ import annotations

import re
from typing import List, Protocol

from pydantic import BaseModel, Field, ValidationError

from app.schemas.common import RiskLevel
from app.services.llm_service import LLMProvider


class HallucinationCheckResult(BaseModel):
    unsupported_claims: List[str] = Field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.low


class HallucinationProvider(Protocol):
    def check(self, original_text: str, rewritten_text: str) -> HallucinationCheckResult:
        ...


class RuleBasedHallucinationProvider:
    HIGH_RISK_TECH_TERMS = [
        "AWS",
        "Azure",
        "GCP",
        "Kubernetes",
        "Docker",
        "CI/CD",
        "Terraform",
        "PostgreSQL",
        "React",
        "FastAPI",
        "Python",
        "TypeScript",
        "Machine Learning",
    ]
    HIGH_RISK_CLAIM_PATTERNS = [
        r"\bdeploy(?:ed|ment|ing)?\b",
        r"\bproduction\b",
        r"\bled\b",
        r"\bleadership\b",
        r"\bmanaged\b",
        r"\bmentored\b",
        r"\bincreased\b",
        r"\breduced\b",
        r"\bimproved\b",
        r"\bsaved\b",
        r"\brevenue\b",
        r"\bcost\b",
    ]
    MEDIUM_RISK_PHRASES = [
        "strategic",
        "advanced",
        "expert",
        "high-impact",
        "cross-functional",
        "enterprise",
    ]

    def check(self, original_text: str, rewritten_text: str) -> HallucinationCheckResult:
        original_lower = original_text.lower()
        rewritten_lower = rewritten_text.lower()
        unsupported_claims: List[str] = []
        high_risk = False

        for term in self.HIGH_RISK_TECH_TERMS:
            if term.lower() in rewritten_lower and term.lower() not in original_lower:
                unsupported_claims.append(f"Introduced unsupported technology: {term}")
                high_risk = True

        for number in _extract_numbers(rewritten_text):
            if number not in _extract_numbers(original_text):
                unsupported_claims.append(f"Introduced unsupported number or metric: {number}")
                high_risk = True

        for pattern in self.HIGH_RISK_CLAIM_PATTERNS:
            match = re.search(pattern, rewritten_lower)
            if match and not re.search(pattern, original_lower):
                unsupported_claims.append(f"Introduced unsupported claim: {match.group(0)}")
                high_risk = True

        if high_risk:
            return HallucinationCheckResult(
                unsupported_claims=_unique(unsupported_claims),
                risk_level=RiskLevel.high,
            )

        for phrase in self.MEDIUM_RISK_PHRASES:
            if phrase in rewritten_lower and phrase not in original_lower:
                unsupported_claims.append(f"Introduced unsupported wording enhancement: {phrase}")

        return HallucinationCheckResult(
            unsupported_claims=_unique(unsupported_claims),
            risk_level=RiskLevel.medium if unsupported_claims else RiskLevel.low,
        )


class OpenAIHallucinationProvider:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    def check(self, original_text: str, rewritten_text: str) -> HallucinationCheckResult:
        prompt = _build_hallucination_prompt(original_text, rewritten_text)
        raw_response = self.llm_provider.generate_json(
            prompt=prompt,
            schema=HallucinationCheckResult.model_json_schema(),
        )
        try:
            return HallucinationCheckResult.model_validate_json(raw_response)
        except ValidationError:
            return RuleBasedHallucinationProvider().check(original_text, rewritten_text)


def build_hallucination_provider(provider_name: str, llm_provider: LLMProvider) -> HallucinationProvider:
    if provider_name == "openai":
        return OpenAIHallucinationProvider(llm_provider=llm_provider)
    return RuleBasedHallucinationProvider()


def _extract_numbers(text: str) -> List[str]:
    return re.findall(r"\b\d+(?:[.,]\d+)?%?\b", text)


def _unique(values: List[str]) -> List[str]:
    seen = set()
    unique_values = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        unique_values.append(value)
    return unique_values


def _build_hallucination_prompt(original_text: str, rewritten_text: str) -> str:
    return f"""
Compare the original resume evidence with the rewritten bullet.
Return JSON with unsupported_claims and risk_level.

Risk rules:
- low: no unsupported claims.
- medium: minor wording enhancement only.
- high: new technology, number, scale, deployment, business result, or leadership claim.

Original evidence:
{original_text}

Rewritten bullet:
{rewritten_text}
""".strip()

