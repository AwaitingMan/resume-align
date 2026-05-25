from __future__ import annotations

from enum import Enum


class ChunkType(str, Enum):
    bullet = "bullet"
    paragraph = "paragraph"
    skill_list = "skill_list"
    heading = "heading"


class RequirementCategory(str, Enum):
    required_skill = "required_skill"
    preferred_skill = "preferred_skill"
    responsibility = "responsibility"
    keyword = "keyword"


class Importance(str, Enum):
    high = "high"
    medium = "medium"
    low = "low"


class SupportLevel(str, Enum):
    strong = "strong"
    partial = "partial"
    weak = "weak"
    missing = "missing"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class SuggestionStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"

