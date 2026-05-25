from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from app.schemas.common import SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.resume import ResumeChunk
from app.schemas.rewrite import RewriteSuggestion


class RewriteService:
    """Mock rewrite service; future implementation will call an LLM through a provider interface."""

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
            chunk = chunks_by_id[chunk_id]
            requirement_texts = [
                requirements_by_id[requirement_id].text
                for requirement_id in requirement_ids
                if requirement_id in requirements_by_id
            ]
            suggestions.append(
                RewriteSuggestion(
                    original_chunk_id=chunk.id,
                    matched_requirement_ids=requirement_ids,
                    original_text=chunk.text,
                    rewritten_text=self._mock_rewrite(chunk.text, requirement_texts),
                    supporting_evidence_ids=[chunk.id],
                    unsupported_claims=[],
                )
            )
        return suggestions

    def _mock_rewrite(self, original_text: str, requirement_texts: List[str]) -> str:
        if not requirement_texts:
            return original_text
        return original_text
