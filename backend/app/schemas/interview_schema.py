from typing import List, Optional
from pydantic import BaseModel


# ---------------------------------
# Interview Question Schema
# ---------------------------------

class InterviewQuestion(BaseModel):

    question: str

    category: str

    difficulty: str

    reason: str

    expected_topics: List[str]


class InterviewQuestionsSchema(BaseModel):

    questions: List[InterviewQuestion]


# ---------------------------------
# Interview Session Schemas
# ---------------------------------

class InterviewStartRequest(BaseModel):

    candidate: dict

    job: dict

    match: dict

    interview: dict


class InterviewAnswerRequest(BaseModel):

    session_id: str

    question_index: int

    answer: str


class InterviewAnswerResponse(BaseModel):

    session_id: str

    question_index: int

    question: str

    answer: str

    evaluation: dict

    next_question: Optional[dict] = None