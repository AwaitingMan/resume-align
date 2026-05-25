from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import Importance, RequirementCategory


class JobRequirement(BaseModel):
    id: str
    category: RequirementCategory
    text: str
    keywords: List[str] = Field(default_factory=list)
    importance: Importance = Importance.medium


class JDAnalysis(BaseModel):
    requirements: List[JobRequirement] = Field(default_factory=list)
    seniority_level: Optional[str] = None
    seniority_signals: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
