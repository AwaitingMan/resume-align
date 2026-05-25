from app.schemas.common import ChunkType, Importance, RequirementCategory, SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.resume import ResumeChunk
from app.services.rewrite_provider import MockRewriteProvider
from app.services.rewrite_service import RewriteService


def test_rewrite_service_generates_for_strong_and_partial_matches() -> None:
    chunks = [
        ResumeChunk(
            id="chunk_1",
            order_index=0,
            section="Experience",
            source_title="Engineer",
            chunk_type=ChunkType.bullet,
            text="Built Python APIs.",
        ),
        ResumeChunk(
            id="chunk_2",
            order_index=1,
            section="Projects",
            source_title="Portfolio",
            chunk_type=ChunkType.bullet,
            text="Created React components.",
        ),
    ]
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
            category=RequirementCategory.preferred_skill,
            text="Experience with React",
            keywords=["React"],
            importance=Importance.medium,
        ),
    ]
    matches = [
        EvidenceMatch(
            requirement_id="req_1",
            chunk_id="chunk_1",
            similarity_score=0.9,
            support_level=SupportLevel.strong,
            reason="test",
        ),
        EvidenceMatch(
            requirement_id="req_2",
            chunk_id="chunk_2",
            similarity_score=0.7,
            support_level=SupportLevel.partial,
            reason="test",
        ),
    ]

    suggestions = RewriteService(
        rewrite_provider=MockRewriteProvider(),
        max_suggestions=10,
    ).generate(chunks, requirements, matches)

    assert len(suggestions) == 2
    assert suggestions[0].original_chunk_id == "chunk_1"
    assert suggestions[0].matched_requirement_ids == ["req_1"]
    assert suggestions[0].supporting_evidence_ids == ["chunk_1"]
    assert suggestions[0].unsupported_claims == []
    assert suggestions[0].rewritten_text == "Built Python APIs."


def test_rewrite_service_skips_weak_and_missing_matches() -> None:
    chunks = [
        ResumeChunk(
            id="chunk_1",
            order_index=0,
            section="Experience",
            source_title="Engineer",
            chunk_type=ChunkType.bullet,
            text="Built Python APIs.",
        )
    ]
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
            category=RequirementCategory.required_skill,
            text="Experience with AWS",
            keywords=["AWS"],
            importance=Importance.high,
        ),
    ]
    matches = [
        EvidenceMatch(
            requirement_id="req_1",
            chunk_id="chunk_1",
            similarity_score=0.52,
            support_level=SupportLevel.weak,
            reason="test",
        ),
        EvidenceMatch(
            requirement_id="req_2",
            chunk_id="chunk_1",
            similarity_score=0.1,
            support_level=SupportLevel.missing,
            reason="test",
        ),
    ]

    suggestions = RewriteService(
        rewrite_provider=MockRewriteProvider(),
        max_suggestions=10,
    ).generate(chunks, requirements, matches)

    assert suggestions == []

