from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from app.schemas.common import SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.resume import ResumeChunk
from app.schemas.rewrite import RewriteSuggestion
from app.services.rewrite_provider import RewriteProvider


class RewriteService:
    def __init__(self, rewrite_provider: RewriteProvider, max_suggestions: int) -> None:
        self.rewrite_provider = rewrite_provider
        self.max_suggestions = max_suggestions

    def generate(
        self,
        chunks: List[ResumeChunk],
        requirements: List[JobRequirement],
        matches: List[EvidenceMatch],
    ) -> List[RewriteSuggestion]:
        chunks_by_id = {chunk.id: chunk for chunk in chunks}
        requirements_by_id = {requirement.id: requirement for requirement in requirements}
        matched_requirements_by_chunk: Dict[str, List[str]] = defaultdict(list)

        for match in matches:
            if match.support_level in {SupportLevel.strong, SupportLevel.partial} and match.chunk_id in chunks_by_id:
                matched_requirements_by_chunk[match.chunk_id].append(match.requirement_id)

        suggestions: List[RewriteSuggestion] = []
        for chunk_id, requirement_ids in matched_requirements_by_chunk.items():
            if len(suggestions) >= self.max_suggestions:
                break
            chunk = chunks_by_id[chunk_id]
            matched_requirements = [
                requirements_by_id[requirement_id]
                for requirement_id in requirement_ids
                if requirement_id in requirements_by_id
            ]
            rewritten_text = self.rewrite_provider.rewrite(
                original_text=chunk.text,
                matched_requirements=matched_requirements,
                supporting_evidence=[chunk.text],
            )
            suggestions.append(
                RewriteSuggestion(
                    original_chunk_id=chunk.id,
                    matched_requirement_ids=[requirement.id for requirement in matched_requirements],
                    original_text=chunk.text,
                    rewritten_text=rewritten_text,
                    supporting_evidence_ids=[chunk.id],
                    unsupported_claims=[],
                )
            )
        return suggestions
