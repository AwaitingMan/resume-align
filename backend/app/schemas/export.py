from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from app.schemas.rewrite import RewriteSuggestion


class MarkdownExportRequest(BaseModel):
    rewrite_suggestions: List[RewriteSuggestion] = Field(default_factory=list)
    include_all: bool = False


class MarkdownExportResponse(BaseModel):
    markdown: str
