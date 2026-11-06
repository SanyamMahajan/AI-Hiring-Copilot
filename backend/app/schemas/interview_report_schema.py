from typing import List

from pydantic import BaseModel, Field


class InterviewReportSchema(BaseModel):

    overall_score: float = Field(
        ge=0,
        le=10
    )

    technical_score: float = Field(
        ge=0,
        le=10
    )

    communication_score: float = Field(
        ge=0,
        le=10
    )

    problem_solving_score: float = Field(
        ge=0,
        le=10
    )

    relevance_score: float = Field(
        ge=0,
        le=10
    )

    completeness_score: float = Field(
        ge=0,
        le=10
    )

    strengths: List[str] = Field(
        default_factory=list
    )

    weaknesses: List[str] = Field(
        default_factory=list
    )

    skill_gaps: List[str] = Field(
        default_factory=list
    )

    recommendation: str

    summary: str