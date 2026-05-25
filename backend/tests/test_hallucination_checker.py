from app.schemas.common import RiskLevel
from app.schemas.rewrite import RewriteSuggestion
from app.services.hallucination_checker import HallucinationChecker
from app.services.hallucination_provider import RuleBasedHallucinationProvider


def test_hallucination_checker_flags_high_risk_unsupported_claims() -> None:
    suggestion = RewriteSuggestion(
        original_chunk_id="chunk_1",
        matched_requirement_ids=["req_1"],
        original_text="Built Python APIs for internal tools.",
        rewritten_text="Deployed Python APIs to AWS production and improved latency by 30%.",
        supporting_evidence_ids=["chunk_1"],
    )

    checked = HallucinationChecker(
        hallucination_provider=RuleBasedHallucinationProvider(),
    ).check([suggestion])

    assert checked[0].risk_level == RiskLevel.high
    assert any("AWS" in claim for claim in checked[0].unsupported_claims)
    assert any("30" in claim for claim in checked[0].unsupported_claims)


def test_hallucination_checker_marks_unchanged_evidence_as_low_risk() -> None:
    suggestion = RewriteSuggestion(
        original_chunk_id="chunk_1",
        matched_requirement_ids=["req_1"],
        original_text="Built Python APIs for internal tools.",
        rewritten_text="Built Python APIs for internal tools.",
        supporting_evidence_ids=["chunk_1"],
    )

    checked = HallucinationChecker(
        hallucination_provider=RuleBasedHallucinationProvider(),
    ).check([suggestion])

    assert checked[0].risk_level == RiskLevel.low
    assert checked[0].unsupported_claims == []

