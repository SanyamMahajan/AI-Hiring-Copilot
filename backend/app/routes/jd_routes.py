from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agents.jd_agent import analyze_job_description


router = APIRouter(
    prefix="/job",
    tags=["Job Description"]
)


class JDRequest(BaseModel):
    job_description: str


@router.post("/analyze")
async def analyze_jd(request: JDRequest):

    if not request.job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    jd_data = analyze_job_description(
        request.job_description
    )

    return {
        "job_description": jd_data.model_dump()
    }