import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.answer_evaluation_prompt import (
    ANSWER_EVALUATION_PROMPT
)

from app.schemas.answer_schema import (
    AnswerEvaluationSchema
)


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


structured_llm = llm.with_structured_output(
    AnswerEvaluationSchema
)


def evaluate_answer(
    question: str,
    expected_topics: list,
    candidate_answer: str,
    resume_data: dict,
    jd_data: dict
):

    prompt = f"""
{ANSWER_EVALUATION_PROMPT}

==================================================
INTERVIEW QUESTION
==================================================
{question}

==================================================
EXPECTED TOPICS
==================================================
{expected_topics}

==================================================
CANDIDATE ANSWER
==================================================
{candidate_answer}

==================================================
CANDIDATE RESUME
==================================================
{resume_data}

==================================================
JOB DESCRIPTION
==================================================
{jd_data}
"""

    result = structured_llm.invoke(prompt)

    return result