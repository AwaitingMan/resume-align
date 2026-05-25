from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class MatchThresholds:
    strong: float = 0.78
    partial: float = 0.62
    weak: float = 0.50


@dataclass(frozen=True)
class Settings:
    app_name: str = "ResumeAlign MVP"
    environment: str = os.getenv("APP_ENV", "local")
    top_k: int = int(os.getenv("MATCH_TOP_K", "3"))
    match_thresholds: MatchThresholds = MatchThresholds(
        strong=float(os.getenv("MATCH_STRONG_THRESHOLD", "0.78")),
        partial=float(os.getenv("MATCH_PARTIAL_THRESHOLD", "0.62")),
        weak=float(os.getenv("MATCH_WEAK_THRESHOLD", "0.50")),
    )


settings = Settings()

