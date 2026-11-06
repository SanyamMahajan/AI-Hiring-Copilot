import uuid


# Temporary in-memory storage
interview_sessions = {}


def create_session(
    candidate: dict,
    job: dict,
    match: dict,
    questions: list
):

    session_id = str(uuid.uuid4())

    interview_sessions[session_id] = {
        "candidate": candidate,
        "job": job,
        "match": match,
        "questions": questions,
        "answers": [],
        "current_question": 0
    }

    return session_id


def get_session(session_id: str):

    return interview_sessions.get(session_id)