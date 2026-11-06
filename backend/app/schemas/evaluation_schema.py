from typing import List
from pydantic import BaseModel, Field


class EvaluationResultSchema(BaseModel):

    decision_valid: bool

    confidence: float = Field(
        ge=0,
        le=1
    )

    score_consistency: str

    issues: List[str] = Field(
        default_factory=list
    )

    recommendation: str

    explanation: str