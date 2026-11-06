from fastapi import APIRouter, HTTPException

from app.schemas.interview_schema import (
    InterviewStartRequest,
    InterviewAnswerRequest,
    InterviewAnswerResponse
)

from app.services.interview_service import (
    create_session,
    get_session,
    update_session,
    save_interview_report,
    get_interview_report
)

from app.agents.answer_evaluation_agent import (
    evaluate_answer
)

from app.agents.interview_report_agent import (
    generate_interview_report
)


router = APIRouter(
    prefix="/interview",
    tags=["Interview"]
)


# =========================================================
# START INTERVIEW
# =========================================================

@router.post("/start")
async def start_interview(
    request: InterviewStartRequest
):

    # ---------------------------------------------
    # 1. Create interview session
    # ---------------------------------------------

    session_id = create_session(
        candidate=request.candidate,
        job=request.job,
        match=request.match,
        interview=request.interview
    )

    # ---------------------------------------------
    # 2. Get created session
    # ---------------------------------------------

    session = get_session(session_id)

    if not session:
        raise HTTPException(
            status_code=500,
            detail="Could not create interview session."
        )

    # ---------------------------------------------
    # 3. Check questions
    # ---------------------------------------------

    questions = session.get("questions", [])

    if not questions:
        raise HTTPException(
            status_code=500,
            detail="No interview questions found."
        )

    # ---------------------------------------------
    # 4. Get first question
    # ---------------------------------------------

    first_question = questions[0]

    # ---------------------------------------------
    # 5. Return first question
    # ---------------------------------------------

    return {
        "session_id": session_id,
        "question_index": 0,
        "question": first_question
    }


# =========================================================
# SUBMIT INTERVIEW ANSWER
# =========================================================

@router.post(
    "/answer",
    response_model=InterviewAnswerResponse
)
async def submit_answer(
    request: InterviewAnswerRequest
):

    # ---------------------------------------------
    # 1. Get interview session
    # ---------------------------------------------

    session = get_session(
        request.session_id
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )

    # ---------------------------------------------
    # 2. Get current question index
    # ---------------------------------------------

    current_index = session.get(
        "current_question",
        0
    )

    questions = session.get(
        "questions",
        []
    )

    # ---------------------------------------------
    # 3. Validate questions
    # ---------------------------------------------

    if not questions:
        raise HTTPException(
            status_code=400,
            detail="No interview questions available."
        )

    # ---------------------------------------------
    # 4. Check if interview already ended
    # ---------------------------------------------

    if current_index >= len(questions):

        raise HTTPException(
            status_code=400,
            detail="Interview has already ended."
        )

    # ---------------------------------------------
    # 5. Validate question index
    # ---------------------------------------------

    if request.question_index != current_index:

        raise HTTPException(
            status_code=400,
            detail="Invalid question index."
        )

    # ---------------------------------------------
    # 6. Get current question
    # ---------------------------------------------

    current_question = questions[current_index]

    question_text = current_question.get(
        "question",
        ""
    )

    expected_topics = current_question.get(
        "expected_topics",
        []
    )

    # ---------------------------------------------
    # 7. Validate answer
    # ---------------------------------------------

    if not request.answer or not request.answer.strip():

        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty."
        )

    # ---------------------------------------------
    # 8. Evaluate candidate answer using AI
    # ---------------------------------------------

    try:

        evaluation_result = evaluate_answer(
            question=question_text,
            expected_topics=expected_topics,
            candidate_answer=request.answer,
            resume_data=session["candidate"],
            jd_data=session["job"]
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Answer evaluation failed: {str(e)}"
        )

    # ---------------------------------------------
    # 9. Convert evaluation to dictionary
    # ---------------------------------------------

    evaluation_data = evaluation_result.model_dump()

    # ---------------------------------------------
    # 10. Store candidate answer
    # ---------------------------------------------

    answer_data = {
        "question_index": current_index,
        "question": current_question,
        "answer": request.answer,
        "evaluation": evaluation_data
    }

    # Make sure answers list exists

    if "answers" not in session:
        session["answers"] = []

    session["answers"].append(
        answer_data
    )

    # ---------------------------------------------
    # 11. Move to next question
    # ---------------------------------------------

    next_index = current_index + 1

    session["current_question"] = next_index

    # ---------------------------------------------
    # 12. Check if interview is completed
    # ---------------------------------------------

    if next_index >= len(questions):

        session["completed"] = True

    else:

        session["completed"] = False

    # ---------------------------------------------
    # 13. Save updated session to MongoDB
    # ---------------------------------------------

    update_session(
        session_id=request.session_id,
        session=session
    )

    # ---------------------------------------------
    # 14. Get next question
    # ---------------------------------------------

    next_question = None

    if next_index < len(questions):

        next_question = questions[next_index]

    # ---------------------------------------------
    # 15. Return answer evaluation + next question
    # ---------------------------------------------

    return {
        "session_id": request.session_id,
        "question_index": current_index,
        "question": question_text,
        "answer": request.answer,
        "evaluation": evaluation_data,
        "next_question": next_question
    }


# =========================================================
# GENERATE FINAL INTERVIEW REPORT
# =========================================================

@router.post("/report")
async def generate_report(
    session_id: str
):

    # ---------------------------------------------
    # 1. Get interview session
    # ---------------------------------------------

    session = get_session(
        session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )

    # ---------------------------------------------
    # 2. Get questions and answers
    # ---------------------------------------------

    questions = session.get(
        "questions",
        []
    )

    answers = session.get(
        "answers",
        []
    )

    # ---------------------------------------------
    # 3. Check interview completion
    # ---------------------------------------------

    if not session.get(
        "completed",
        False
    ):

        raise HTTPException(
            status_code=400,
            detail="Interview is not completed yet."
        )

    # ---------------------------------------------
    # 4. Extra safety check
    # ---------------------------------------------

    if len(answers) < len(questions):

        raise HTTPException(
            status_code=400,
            detail="Not all interview questions have been answered."
        )

    # ---------------------------------------------
    # 5. Check if report already exists
    # ---------------------------------------------

    existing_report = session.get(
        "report"
    )

    if existing_report:

        return {
            "session_id": session_id,
            "report": existing_report
        }

    # ---------------------------------------------
    # 6. Generate final AI report
    # ---------------------------------------------

    try:

        report_result = generate_interview_report(

            candidate_data=session["candidate"],

            job_data=session["job"],

            match_data=session["match"],

            interview_answers=answers
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Interview report generation failed: {str(e)}"
        )

    # ---------------------------------------------
    # 7. Convert Pydantic result to dictionary
    # ---------------------------------------------

    report_data = report_result.model_dump()

    # ---------------------------------------------
    # 8. Save report to MongoDB
    # ---------------------------------------------

    saved = save_interview_report(
        session_id=session_id,
        report=report_data
    )

    if not saved:

        raise HTTPException(
            status_code=500,
            detail="Could not save interview report."
        )

    # ---------------------------------------------
    # 9. Return final report
    # ---------------------------------------------

    return {
        "session_id": session_id,
        "report": report_data
    }


# =========================================================
# GET SAVED INTERVIEW REPORT
# =========================================================

@router.get("/report/{session_id}")
async def get_saved_report(
    session_id: str
):

    # ---------------------------------------------
    # 1. Get saved report
    # ---------------------------------------------

    report = get_interview_report(
        session_id
    )

    # ---------------------------------------------
    # 2. Check if report exists
    # ---------------------------------------------

    if report is None:

        raise HTTPException(
            status_code=404,
            detail="Interview report not found."
        )

    # ---------------------------------------------
    # 3. Return saved report
    # ---------------------------------------------

    return {
        "session_id": session_id,
        "report": report
    }