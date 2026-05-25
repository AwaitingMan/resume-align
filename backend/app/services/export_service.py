from __future__ import annotations

from typing import List

from app.schemas.common import SuggestionStatus
from app.schemas.rewrite import RewriteSuggestion


class MarkdownExportService:
    def export(self, suggestions: List[RewriteSuggestion]) -> str:
        lines = ["# Tailored Resume Suggestions", ""]
        for suggestion in suggestions:
            if suggestion.status == SuggestionStatus.rejected:
                continue
            lines.append(f"- {suggestion.rewritten_text}")
        return "\n".join(lines).strip() + "\n"
