from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class MatchThresholds:
    strong: float = 0.78
    partial: float = 0.62
    weak: float = 0.50


@dataclass(frozen=True)
class Settings:
    app_name: str = "ResumeAlign MVP"
    environment: str = os.getenv("APP_ENV", "local")
    cors_origins: Optional[List[str]] = None
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock").lower()
    embedding_provider: str = os.getenv("EMBEDDING_PROVIDER", "fake").lower()
    rewrite_provider: str = os.getenv("REWRITE_PROVIDER", "mock").lower()
    hallucination_provider: str = os.getenv("HALLUCINATION_PROVIDER", "rule_based").lower()
    openai_llm_model: str = os.getenv("OPENAI_LLM_MODEL", "gpt-4.1-mini")
    openai_embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    enable_keyword_fallback: bool = os.getenv("ENABLE_KEYWORD_FALLBACK", "true").lower() in {"1", "true", "yes"}
    top_k: int = int(os.getenv("MATCH_TOP_K", "3"))
    max_rewrite_suggestions: int = int(os.getenv("MAX_REWRITE_SUGGESTIONS", "10"))
    match_thresholds: MatchThresholds = MatchThresholds(
        strong=float(os.getenv("MATCH_STRONG_THRESHOLD", "0.78")),
        partial=float(os.getenv("MATCH_PARTIAL_THRESHOLD", "0.62")),
        weak=float(os.getenv("MATCH_WEAK_THRESHOLD", "0.50")),
    )

    def __post_init__(self) -> None:
        if self.cors_origins is None:
            raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
            object.__setattr__(
                self,
                "cors_origins",
                [origin.strip() for origin in raw_origins.split(",") if origin.strip()],
            )


settings = Settings()
