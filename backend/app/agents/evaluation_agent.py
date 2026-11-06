import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.evaluation_prompt import EVALUATION_PROMPT
from app.schemas.evaluation_schema import EvaluationResultSchema


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


structured_llm = llm.with_structured_output(
    EvaluationResultSchema
)


def evaluate_match(
    resume_data,
    jd_data,
    match_data
):

    prompt = f"""
    {EVALUATION_PROMPT}

    CANDIDATE RESUME:
    -----------------
    {resume_data}
    -----------------

    JOB DESCRIPTION:
    -----------------
    {jd_data}
    -----------------

    MATCHING RESULT:
    -----------------
    {match_data}
    -----------------

    Evaluate the matching decision.
    """

    result = structured_llm.invoke(prompt)

    return result