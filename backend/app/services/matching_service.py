from __future__ import annotations

import re
from typing import Dict, List, Set, Tuple

from app.config import MatchThresholds
from app.schemas.common import RequirementCategory, SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.resume import ResumeChunk
from app.services.embedding_service import EmbeddingProvider
from app.storage.vector_store import VectorRecord, VectorStore


class MatchingService:
    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
        thresholds: MatchThresholds,
        top_k: int,
        enable_keyword_fallback: bool = True,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self.thresholds = thresholds
        self.top_k = top_k
        self.enable_keyword_fallback = enable_keyword_fallback

    def match(self, requirements: List[JobRequirement], chunks: List[ResumeChunk]) -> List[EvidenceMatch]:
        chunks_by_id = {chunk.id: chunk for chunk in chunks}
        self.vector_store.clear()
        chunk_embeddings = self.embedding_provider.embed_texts([self._chunk_embedding_text(chunk) for chunk in chunks])
        self.vector_store.upsert(
            [
                VectorRecord(
                    id=chunk.id,
                    text=chunk.text,
                    embedding=embedding,
                    metadata={"section": chunk.section, "order_index": chunk.order_index},
                )
                for chunk, embedding in zip(chunks, chunk_embeddings)
            ]
        )

        matches: List[EvidenceMatch] = []
        requirement_embeddings = self.embedding_provider.embed_texts([requirement.text for requirement in requirements])
        for requirement, embedding in zip(requirements, requirement_embeddings):
            results = self.vector_store.search(embedding, top_k=self.top_k)
            if not results:
                matches.append(
                    EvidenceMatch(
                        requirement_id=requirement.id,
                        chunk_id="",
                        similarity_score=0.0,
                        support_level=SupportLevel.missing,
                        reason="No resume evidence available.",
                    )
                )
                continue
            for result in results:
                chunk = chunks_by_id[result.record.id]
                semantic_support_level = self._support_level(result.score)
                support_level, matched_keywords = self._support_level_with_keyword_fallback(
                    requirement=requirement,
                    chunk=chunk,
                    semantic_support_level=semantic_support_level,
                )
                matches.append(
                    EvidenceMatch(
                        requirement_id=requirement.id,
                        chunk_id=result.record.id,
                        similarity_score=round(result.score, 4),
                        support_level=support_level,
                        reason=self._match_reason(
                            semantic_support_level=semantic_support_level,
                            final_support_level=support_level,
                            matched_keywords=matched_keywords,
                        ),
                    )
                )
        return matches

    def _support_level(self, score: float) -> SupportLevel:
        if score >= self.thresholds.strong:
            return SupportLevel.strong
        if score >= self.thresholds.partial:
            return SupportLevel.partial
        if score >= self.thresholds.weak:
            return SupportLevel.weak
        return SupportLevel.missing

    def _chunk_embedding_text(self, chunk: ResumeChunk) -> str:
        return f"{chunk.section} {chunk.source_title} {chunk.text}"

    def _support_level_with_keyword_fallback(
        self,
        requirement: JobRequirement,
        chunk: ResumeChunk,
        semantic_support_level: SupportLevel,
    ) -> Tuple[SupportLevel, List[str]]:
        if not self.enable_keyword_fallback:
            return semantic_support_level, []

        matched_keywords = self._matched_keywords(requirement, chunk)
        if not matched_keywords:
            return semantic_support_level, []

        keyword_support_level = SupportLevel.partial
        if len(matched_keywords) >= 2 or requirement.category == RequirementCategory.required_skill:
            keyword_support_level = SupportLevel.strong

        return self._max_support_level(semantic_support_level, keyword_support_level), matched_keywords

    def _matched_keywords(self, requirement: JobRequirement, chunk: ResumeChunk) -> List[str]:
        chunk_tokens = _tokens(chunk.text)
        skill_tokens_by_skill = {skill: _tokens(skill) for skill in chunk.skills}
        matched_keywords = []

        for keyword in requirement.keywords:
            keyword_tokens = _tokens(keyword)
            if not keyword_tokens:
                continue
            if keyword_tokens.issubset(chunk_tokens) or any(
                keyword_tokens == skill_tokens for skill_tokens in skill_tokens_by_skill.values()
            ):
                matched_keywords.append(keyword)

        return matched_keywords

    def _max_support_level(self, left: SupportLevel, right: SupportLevel) -> SupportLevel:
        order: Dict[SupportLevel, int] = {
            SupportLevel.missing: 0,
            SupportLevel.weak: 1,
            SupportLevel.partial: 2,
            SupportLevel.strong: 3,
        }
        return left if order[left] >= order[right] else right

    def _match_reason(
        self,
        semantic_support_level: SupportLevel,
        final_support_level: SupportLevel,
        matched_keywords: List[str],
    ) -> str:
        reason = f"Semantic match using configured embeddings; semantic_support={semantic_support_level.value}."
        if matched_keywords:
            keywords = ", ".join(matched_keywords)
            reason += (
                f" Keyword overlap fallback matched [{keywords}] and final_support={final_support_level.value}; "
                "similarity_score was not modified."
            )
        else:
            reason += f" Keyword overlap fallback not triggered; final_support={final_support_level.value}."
        return reason


def _tokens(text: str) -> Set[str]:
    return set(re.findall(r"[a-z0-9+#]+", text.lower()))
