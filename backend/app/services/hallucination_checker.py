from __future__ import annotations

from typing import List

from app.schemas.rewrite import RewriteSuggestion
from app.services.hallucination_provider import HallucinationProvider


class HallucinationChecker:
    def __init__(self, hallucination_provider: HallucinationProvider) -> None:
        self.hallucination_provider = hallucination_provider

    def check(self, suggestions: List[RewriteSuggestion]) -> List[RewriteSuggestion]:
        checked: List[RewriteSuggestion] = []
        for suggestion in suggestions:
            result = self.hallucination_provider.check(
                original_text=suggestion.original_text,
                rewritten_text=suggestion.rewritten_text,
            )
            checked.append(
                suggestion.model_copy(
                    update={
                        "unsupported_claims": result.unsupported_claims,
                        "risk_level": result.risk_level,
                    }
                )
            )
        return checked
