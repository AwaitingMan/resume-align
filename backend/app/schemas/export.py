from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from app.schemas.job import JobRequirement
from app.schemas.resume import ResumeChunk
from app.schemas.rewrite import RewriteSuggestion


class MarkdownExportRequest(BaseModel):
    rewrite_suggestions: List[RewriteSuggestion] = Field(default_factory=list)
    job_requirements: List[JobRequirement] = Field(default_factory=list)
    resume_chunks: List[ResumeChunk] = Field(default_factory=list)
    include_all: bool = False


class MarkdownExportResponse(BaseModel):
    markdown: str
