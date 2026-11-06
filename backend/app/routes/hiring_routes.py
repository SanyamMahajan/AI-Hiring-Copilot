from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import os
import shutil

from app.services.pdf_service import extract_text_from_pdf
from app.graph.hiring_graph import hiring_graph


router = APIRouter(
    prefix="/hiring",
    tags=["Hiring Workflow"]
)


@router.post("/analyze")
async def analyze_candidate(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):

    # Validate file type
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    # Save resume
    upload_dir = "uploads/resumes"
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(
        upload_dir,
        resume.filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            resume.file,
            buffer
        )

    # Extract resume text
    resume_text = extract_text_from_pdf(file_path)

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from resume."
        )

    # Validate JD
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # Run LangGraph
    initial_state = {
        "resume_text": resume_text,
        "job_description": job_description
    }

    result = hiring_graph.invoke(initial_state)

    # Return complete hiring analysis
    return {
        "candidate": result["resume_data"],
        "job": result["jd_data"],
        "match": result["match_data"],
        "evaluation": result["evaluation_data"],
        "interview": result["interview_data"]
    }