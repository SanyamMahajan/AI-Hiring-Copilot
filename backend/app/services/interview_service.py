import uuid
from datetime import datetime, timedelta

from app.database import interview_sessions_collection


# =========================================================
# Session Configuration
# =========================================================

SESSION_EXPIRY_MINUTES = 60


# =========================================================
# CREATE INTERVIEW SESSION
# =========================================================

def create_session(
    candidate: dict,
    job: dict,
    match: dict,
    interview: dict
):
    """
    Create a new interview session and save it in MongoDB.
    """

    session_id = str(uuid.uuid4())

    now = datetime.utcnow()

    # Get questions safely
    questions = interview.get("questions", [])

    session = {
        "session_id": session_id,

        "candidate": candidate,

        "job": job,

        "match": match,

        "questions": questions,

        "answers": [],

        "current_question": 0,

        "created_at": now,

        "expires_at": now + timedelta(
            minutes=SESSION_EXPIRY_MINUTES
        ),

        "completed": False,

        "report": None
    }

    # Save session to MongoDB
    interview_sessions_collection.insert_one(session)

    return session_id


# =========================================================
# GET INTERVIEW SESSION
# =========================================================

def get_session(
    session_id: str
):
    """
    Get an interview session from MongoDB.

    Returns:
        session dictionary
        None if session doesn't exist or expired
    """

    session = interview_sessions_collection.find_one(
        {
            "session_id": session_id
        }
    )

    # Session not found
    if not session:
        return None

    # Check session expiry
    if datetime.utcnow() > session["expires_at"]:

        # Delete expired session
        interview_sessions_collection.delete_one(
            {
                "session_id": session_id
            }
        )

        return None

    # Remove MongoDB internal ObjectId
    session.pop("_id", None)

    return session


# =========================================================
# UPDATE INTERVIEW SESSION
# =========================================================

def update_session(
    session_id: str,
    session: dict
):
    """
    Update an existing interview session in MongoDB.
    """

    # Don't modify the original session dictionary
    # Remove MongoDB's internal _id if present
    session_data = {
        key: value
        for key, value in session.items()
        if key != "_id"
    }

    result = interview_sessions_collection.update_one(
        {
            "session_id": session_id
        },
        {
            "$set": session_data
        }
    )

    return result.matched_count > 0


# =========================================================
# SAVE INTERVIEW REPORT
# =========================================================

def save_interview_report(
    session_id: str,
    report: dict
):
    """
    Save the final AI-generated interview report
    inside the interview session document.
    """

    result = interview_sessions_collection.update_one(
        {
            "session_id": session_id
        },
        {
            "$set": {
                "report": report,
                "completed": True
            }
        }
    )

    return result.matched_count > 0


# =========================================================
# GET SAVED INTERVIEW REPORT
# =========================================================

def get_interview_report(
    session_id: str
):
    """
    Get the saved interview report from MongoDB.
    """

    session = interview_sessions_collection.find_one(
        {
            "session_id": session_id
        },
        {
            "_id": 0,
            "report": 1
        }
    )

    # Session doesn't exist
    if not session:
        return None

    # Report doesn't exist
    return session.get("report")


# =========================================================
# DELETE INTERVIEW SESSION
# =========================================================

def delete_session(
    session_id: str
):
    """
    Delete an interview session from MongoDB.
    """

    result = interview_sessions_collection.delete_one(
        {
            "session_id": session_id
        }
    )

    return result.deleted_count > 0