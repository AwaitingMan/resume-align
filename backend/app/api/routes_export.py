from __future__ import annotations

from fastapi import APIRouter

from app.schemas.export import MarkdownExportRequest, MarkdownExportResponse
from app.services.export_service import MarkdownExportService

router = APIRouter(prefix="/export", tags=["export"])


@router.post("/markdown", response_model=MarkdownExportResponse)
def export_markdown(request: MarkdownExportRequest) -> MarkdownExportResponse:
    markdown = MarkdownExportService().export(
        suggestions=request.rewrite_suggestions,
        include_all=request.include_all,
        job_requirements=request.job_requirements,
        resume_chunks=request.resume_chunks,
    )
    return MarkdownExportResponse(markdown=markdown)
