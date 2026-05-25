from __future__ import annotations

from typing import List

from app.schemas.common import SuggestionStatus
from app.schemas.rewrite import RewriteSuggestion


class MarkdownExportService:
    def export(self, suggestions: List[RewriteSuggestion], include_all: bool = False) -> str:
        lines = ["# Tailored Resume Suggestions", ""]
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
                    _format_list(suggestion.matched_requirement_ids),
                    "",
                    "### Supporting Evidence",
                    "",
                    _format_list(suggestion.supporting_evidence_ids),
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
