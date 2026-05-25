from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from app.schemas.job import JobRequirement
from app.schemas.match import EvidenceMatch
from app.schemas.resume import ResumeChunk
from app.schemas.rewrite import RewriteSuggestion


class ComponentScores(BaseModel):
    required_skill_coverage: float = 0.0
    responsibility_coverage: float = 0.0
    evidence_strength: float = 0.0
    preferred_skill_coverage: float = 0.0


class AnalysisReport(BaseModel):
    analysis_id: str
    overall_score: int
    component_scores: ComponentScores
    required_skill_coverage: float
    preferred_skill_coverage: float
    evidence_strength: float
    responsibility_coverage: float
    missing_requirements: List[str] = Field(default_factory=list)
    seniority_signals: List[str] = Field(default_factory=list)
    job_keywords: List[str] = Field(default_factory=list)
    job_requirements: List[JobRequirement] = Field(default_factory=list)
    resume_chunks: List[ResumeChunk] = Field(default_factory=list)
    matches: List[EvidenceMatch] = Field(default_factory=list)
    rewrite_suggestions: List[RewriteSuggestion] = Field(default_factory=list)
