from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agents.match_agent import match_candidate


router = APIRouter(
    prefix="/match",
    tags=["Candidate Matching"]
)


class MatchRequest(BaseModel):
    resume: dict
    job_description: dict


@router.post("/analyze")
async def analyze_match(request: MatchRequest):

    if not request.resume:
        raise HTTPException(
            status_code=400,
            detail="Resume data is required."
        )

    if not request.job_description:
        raise HTTPException(
            status_code=400,
            detail="Job description data is required."
        )

    result = match_candidate(
        request.resume,
        request.job_description
    )

    return {
        "match": result.model_dump()
    }