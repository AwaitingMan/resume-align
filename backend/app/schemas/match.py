from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import SupportLevel


class EvidenceMatch(BaseModel):
    requirement_id: str
    chunk_id: str
    similarity_score: float
    support_level: SupportLevel
    reason: str

