from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Protocol


@dataclass(frozen=True)
class VectorRecord:
    id: str
    text: str
    embedding: List[float]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VectorSearchResult:
    record: VectorRecord
    score: float


class VectorStore(Protocol):
    def upsert(self, records: List[VectorRecord]) -> None:
        ...

    def search(self, embedding: List[float], top_k: int) -> List[VectorSearchResult]:
        ...

    def clear(self) -> None:
        ...


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._records: Dict[str, VectorRecord] = {}

    def upsert(self, records: List[VectorRecord]) -> None:
        for record in records:
            self._records[record.id] = record

    def search(self, embedding: List[float], top_k: int) -> List[VectorSearchResult]:
        scored = [
            VectorSearchResult(record=record, score=cosine_similarity(embedding, record.embedding))
            for record in self._records.values()
        ]
        return sorted(scored, key=lambda result: result.score, reverse=True)[:top_k]

    def clear(self) -> None:
        self._records.clear()


def cosine_similarity(left: List[float], right: List[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return dot / (left_norm * right_norm)
