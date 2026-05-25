from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from app.schemas.common import RiskLevel, SuggestionStatus


class RewriteSuggestion(BaseModel):
    original_chunk_id: str
    matched_requirement_ids: List[str] = Field(default_factory=list)
    original_text: str
    rewritten_text: str
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    unsupported_claims: List[str] = Field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.low
    status: SuggestionStatus = SuggestionStatus.pending
