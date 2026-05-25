from __future__ import annotations

from typing import Any, Dict, Optional, Protocol


class AnalysisStore(Protocol):
    def save(self, analysis_id: str, payload: Dict[str, Any]) -> None:
        ...


class InMemoryAnalysisStore:
    def __init__(self) -> None:
        self._items: Dict[str, Dict[str, Any]] = {}

    def save(self, analysis_id: str, payload: Dict[str, Any]) -> None:
        self._items[analysis_id] = payload

    def get(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        return self._items.get(analysis_id)
