from typing import List

from app.config import MatchThresholds
from app.schemas.common import Importance, RequirementCategory, SupportLevel
from app.schemas.job import JobRequirement
from app.schemas.resume import ResumeChunk
from app.schemas.common import ChunkType
from app.services.matching_service import MatchingService
from app.storage.vector_store import InMemoryVectorStore


class SimpleFakeEmbeddingProvider:
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        vectors = []
        for text in texts:
            lower = text.lower()
            vectors.append(
                [
                    1.0 if "python" in lower or "fastapi" in lower else 0.0,
                    1.0 if "react" in lower else 0.0,
                ]
            )
        return vectors


def test_matching_service_retrieves_top_k_and_support_levels() -> None:
    chunks = [
        ResumeChunk(
            id="chunk_python",
            order_index=0,
            section="Experience",
            source_title="Engineer",
            chunk_type=ChunkType.bullet,
            text="Built Python FastAPI services.",
        ),
        ResumeChunk(
            id="chunk_react",
            order_index=1,
            section="Projects",
            source_title="Portfolio",
            chunk_type=ChunkType.bullet,
            text="Created React UI components.",
        ),
    ]
    requirements = [
        JobRequirement(
            id="req_python",
            category=RequirementCategory.required_skill,
            text="Experience with Python",
            keywords=["Python"],
            importance=Importance.high,
        )
    ]

    matches = MatchingService(
        embedding_provider=SimpleFakeEmbeddingProvider(),
        vector_store=InMemoryVectorStore(),
        thresholds=MatchThresholds(strong=0.95, partial=0.60, weak=0.25),
        top_k=1,
    ).match(requirements, chunks)

    assert len(matches) == 1
    assert matches[0].chunk_id == "chunk_python"
    assert matches[0].support_level == SupportLevel.strong
