from typing import List
from pydantic import BaseModel, Field


class AnswerEvaluationSchema(BaseModel):

    technical_score: int = Field(
        ge=0,
        le=10
    )

    problem_solving_score: int = Field(
        ge=0,
        le=10
    )

    relevance_score: int = Field(
        ge=0,
        le=10
    )

    completeness_score: int = Field(
        ge=0,
        le=10
    )

    communication_score: int = Field(
        ge=0,
        le=10
    )

    overall_score: float = Field(
        ge=0,
        le=10
    )

    is_correct: bool

    strengths: List[str] = Field(
        default_factory=list
    )

    improvements: List[str] = Field(
        default_factory=list
    )

    feedback: str