from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil

from app.services.pdf_service import extract_text_from_pdf
from app.agents.resume_agent import analyze_resume


router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):

    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    # Create upload directory
    upload_dir = "uploads/resumes"
    os.makedirs(upload_dir, exist_ok=True)

    # Save PDF
    file_path = os.path.join(
        upload_dir,
        file.filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract text from PDF
    resume_text = extract_text_from_pdf(file_path)

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from the resume."
        )

    # Analyze resume using Gemini
    resume_data = analyze_resume(resume_text)

    return {
        "filename": file.filename,
        "resume": resume_data.model_dump()
    }