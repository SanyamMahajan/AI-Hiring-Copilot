from typing import List
from pydantic import BaseModel


class FinalInterviewReport(BaseModel):

    overall_score: float

    technical_score: float

    relevance_score: float

    completeness_score: float

    communication_score: float

    strengths: List[str]

    weaknesses: List[str]

    skill_gaps: List[str]

    recommendation: str

    summary: str