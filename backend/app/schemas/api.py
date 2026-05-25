from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.report import AnalysisReport


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    job_description: str = Field(min_length=1)


class AnalyzeResponse(BaseModel):
    report: AnalysisReport

