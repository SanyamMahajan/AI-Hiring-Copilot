from fastapi import APIRouter, HTTPException

from app.services.interview_service import get_session
from app.agents.final_report_agent import generate_final_report


router = APIRouter(
    prefix="/interview",
    tags=["Interview Report"]
)


@router.post("/report/{session_id}")
async def generate_report(
    session_id: str
):

    # ---------------------------------------------
    # 1. Get interview session
    # ---------------------------------------------

    session = get_session(session_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )


    # ---------------------------------------------
    # 2. Check whether interview was completed
    # ---------------------------------------------

    questions = session["questions"]
    answers = session["answers"]

    if len(answers) < len(questions):

        raise HTTPException(
            status_code=400,
            detail="Interview is not completed yet."
        )


    # ---------------------------------------------
    # 3. Generate final report
    # ---------------------------------------------

    report = generate_final_report(
        candidate=session["candidate"],
        job=session["job"],
        match=session["match"],
        answers=answers
    )


    # ---------------------------------------------
    # 4. Store report in session
    # ---------------------------------------------

    session["final_report"] = report.model_dump()


    # ---------------------------------------------
    # 5. Return report
    # ---------------------------------------------

    return {
        "session_id": session_id,
        "report": report.model_dump()
    }