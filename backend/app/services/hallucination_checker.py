from __future__ import annotations

from typing import List

from app.schemas.common import RiskLevel
from app.schemas.rewrite import RewriteSuggestion


class HallucinationChecker:
    """Placeholder checker that preserves the contract for future LLM-based validation."""

    def check(self, suggestions: List[RewriteSuggestion]) -> List[RewriteSuggestion]:
        checked: List[RewriteSuggestion] = []
        for suggestion in suggestions:
            checked.append(
                suggestion.model_copy(
                    update={
                        "unsupported_claims": [],
                        "risk_level": RiskLevel.low,
                    }
                )
            )
        return checked
