from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field

from app.schemas.common import ChunkType


class ResumeChunk(BaseModel):
    id: str
    order_index: int
    section: str = "Unknown"
    source_title: str = "Resume"
    chunk_type: ChunkType
    text: str
    skills: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
