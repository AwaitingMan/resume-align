from __future__ import annotations

from fastapi import APIRouter

from app.schemas.api import AnalyzeRequest
from app.schemas.report import AnalysisReport
from app.services.pipeline_service import PipelineService

router = APIRouter()


@router.post("/analyze", response_model=AnalysisReport)
def analyze(request: AnalyzeRequest) -> AnalysisReport:
    return PipelineService().analyze(
        resume_text=request.resume_text,
        job_description=request.job_description,
    )
