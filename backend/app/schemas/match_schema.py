from typing import List
from pydantic import BaseModel, Field


class MatchResultSchema(BaseModel):
    overall_score: float = 0

    skill_match_score: float = 0
    experience_match_score: float = 0
    education_match_score: float = 0

    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    preferred_matches: List[str] = Field(default_factory=list)

    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)

    recommendation: str = ""

    reasoning: str = ""