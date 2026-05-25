from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

from app.schemas.common import RequirementCategory, SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.report import ComponentScores


SUPPORT_WEIGHTS = {
    SupportLevel.strong: 1.0,
    SupportLevel.partial: 0.65,
    SupportLevel.weak: 0.25,
    SupportLevel.missing: 0.0,
}


class ScoringService:
    def score(
        self,
        requirements: List[JobRequirement],
        matches: List[EvidenceMatch],
    ) -> Tuple[int, ComponentScores, List[str]]:
        best_support_by_requirement = self._best_support_by_requirement(matches)
        component_scores = ComponentScores(
            required_skill_coverage=self._category_coverage(
                requirements,
                best_support_by_requirement,
                RequirementCategory.required_skill,
            ),
            responsibility_coverage=self._category_coverage(
                requirements,
                best_support_by_requirement,
                RequirementCategory.responsibility,
            ),
            evidence_strength=self._evidence_strength(requirements, best_support_by_requirement),
            preferred_skill_coverage=self._category_coverage(
                requirements,
                best_support_by_requirement,
                RequirementCategory.preferred_skill,
            ),
        )
        overall_score = round(
            100
            * (
                0.40 * component_scores.required_skill_coverage
                + 0.25 * component_scores.responsibility_coverage
                + 0.20 * component_scores.evidence_strength
                + 0.15 * component_scores.preferred_skill_coverage
            )
        )
        missing_requirements = [
            requirement.text
            for requirement in requirements
            if best_support_by_requirement.get(requirement.id, SupportLevel.missing)
            in {SupportLevel.weak, SupportLevel.missing}
        ]
        return overall_score, component_scores, missing_requirements

    def _best_support_by_requirement(self, matches: List[EvidenceMatch]) -> Dict[str, SupportLevel]:
        grouped: Dict[str, List[SupportLevel]] = defaultdict(list)
        for match in matches:
            grouped[match.requirement_id].append(match.support_level)
        return {
            requirement_id: max(levels, key=lambda level: SUPPORT_WEIGHTS[level])
            for requirement_id, levels in grouped.items()
        }

    def _category_coverage(
        self,
        requirements: List[JobRequirement],
        best_support_by_requirement: Dict[str, SupportLevel],
        category: RequirementCategory,
    ) -> float:
        category_requirements = [requirement for requirement in requirements if requirement.category == category]
        if not category_requirements:
            return 1.0
        score = sum(
            SUPPORT_WEIGHTS[best_support_by_requirement.get(requirement.id, SupportLevel.missing)]
            for requirement in category_requirements
        )
        return round(score / len(category_requirements), 4)

    def _evidence_strength(
        self,
        requirements: List[JobRequirement],
        best_support_by_requirement: Dict[str, SupportLevel],
    ) -> float:
        if not requirements:
            return 0.0
        score = sum(
            SUPPORT_WEIGHTS[best_support_by_requirement.get(requirement.id, SupportLevel.missing)]
            for requirement in requirements
        )
        return round(score / len(requirements), 4)
