from __future__ import annotations

from typing import Dict, List, Optional

from app.schemas.common import SuggestionStatus
from app.schemas.job import JobRequirement
from app.schemas.resume import ResumeChunk
from app.schemas.rewrite import RewriteSuggestion


class MarkdownExportService:
    def export(
        self,
        suggestions: List[RewriteSuggestion],
        include_all: bool = False,
        job_requirements: Optional[List[JobRequirement]] = None,
        resume_chunks: Optional[List[ResumeChunk]] = None,
    ) -> str:
        lines = ["# Tailored Resume Suggestions", ""]
        requirement_lookup = {
            requirement.id: requirement.text for requirement in job_requirements or []
        }
        chunk_lookup = {
            chunk.id: chunk.text for chunk in resume_chunks or []
        }
        exportable_suggestions = [
            suggestion
            for suggestion in suggestions
            if include_all or suggestion.status == SuggestionStatus.accepted
        ]

        if not exportable_suggestions:
            lines.append("_No accepted rewrite suggestions to export._")
            return "\n".join(lines).strip() + "\n"

        for index, suggestion in enumerate(exportable_suggestions, start=1):
            if not include_all and suggestion.status != SuggestionStatus.accepted:
                continue
            lines.extend(
                [
                    f"## Suggestion {index}",
                    "",
                    "### Original",
                    "",
                    suggestion.original_text,
                    "",
                    "### Rewritten",
                    "",
                    suggestion.rewritten_text,
                    "",
                    "### Matched Requirements",
                    "",
                    _format_list(_resolve_ids(suggestion.matched_requirement_ids, requirement_lookup)),
                    "",
                    "### Supporting Evidence",
                    "",
                    _format_list(_resolve_ids(suggestion.supporting_evidence_ids, chunk_lookup)),
                    "",
                    "### Risk",
                    "",
                    f"- Risk level: {suggestion.risk_level.value}",
                    f"- Status: {suggestion.status.value}",
                    "",
                    "### Unsupported Claims",
                    "",
                    _format_list(suggestion.unsupported_claims) if suggestion.unsupported_claims else "- None",
                    "",
                ]
            )
        return "\n".join(lines).strip() + "\n"


def _format_list(values: List[str]) -> str:
    if not values:
        return "- None"
    return "\n".join(f"- {value}" for value in values)


def _resolve_ids(ids: List[str], lookup: Dict[str, str]) -> List[str]:
    return [lookup.get(item_id, item_id) for item_id in ids]
