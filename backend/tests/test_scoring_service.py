from app.schemas.common import Importance, RequirementCategory, SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.services.scoring_service import SCORE_WEIGHTS, ScoringService


def test_scoring_service_returns_component_scores() -> None:
    requirements = [
        JobRequirement(
            id="req_1",
            category=RequirementCategory.required_skill,
            text="Experience with Python",
            keywords=["Python"],
            importance=Importance.high,
        ),
        JobRequirement(
            id="req_2",
            category=RequirementCategory.responsibility,
            text="Build APIs",
            keywords=["API"],
            importance=Importance.medium,
        ),
        JobRequirement(
            id="req_3",
            category=RequirementCategory.preferred_skill,
            text="React experience",
            keywords=["React"],
            importance=Importance.low,
        ),
    ]
    matches = [
        EvidenceMatch(
            requirement_id="req_1",
            chunk_id="chunk_1",
            similarity_score=0.82,
            support_level=SupportLevel.strong,
            reason="test",
        ),
        EvidenceMatch(
            requirement_id="req_2",
            chunk_id="chunk_2",
            similarity_score=0.64,
            support_level=SupportLevel.partial,
            reason="test",
        ),
        EvidenceMatch(
            requirement_id="req_3",
            chunk_id="chunk_3",
            similarity_score=0.2,
            support_level=SupportLevel.missing,
            reason="test",
        ),
    ]

    overall, components, missing = ScoringService().score(requirements, matches)

    assert components.required_skill_coverage == 1.0
    assert components.responsibility_coverage == 0.65
    assert components.preferred_skill_coverage == 0.0
    assert components.evidence_strength == 0.55
    expected_overall = round(
        100
        * (
            SCORE_WEIGHTS["required_skill_coverage"] * components.required_skill_coverage
            + SCORE_WEIGHTS["responsibility_coverage"] * components.responsibility_coverage
            + SCORE_WEIGHTS["evidence_strength"] * components.evidence_strength
            + SCORE_WEIGHTS["preferred_skill_coverage"] * components.preferred_skill_coverage
        )
    )
    assert expected_overall == 67
    assert overall == expected_overall
    assert missing == ["React experience"]
