from __future__ import annotations

from typing import Any, Dict, Optional


class PipelineError(Exception):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class JDParseError(PipelineError):
    pass


class ProviderConfigurationError(PipelineError):
    pass

