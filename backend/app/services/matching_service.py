from __future__ import annotations

from typing import List

from app.config import MatchThresholds
from app.schemas.common import SupportLevel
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
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self.thresholds = thresholds
        self.top_k = top_k

    def match(self, requirements: List[JobRequirement], chunks: List[ResumeChunk]) -> List[EvidenceMatch]:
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
                support_level = self._support_level(result.score)
                matches.append(
                    EvidenceMatch(
                        requirement_id=requirement.id,
                        chunk_id=result.record.id,
                        similarity_score=round(result.score, 4),
                        support_level=support_level,
                        reason=f"Mock semantic match using local deterministic embeddings; support={support_level.value}.",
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
