import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.interview_prompt import INTERVIEW_PROMPT
from app.schemas.interview_schema import InterviewQuestionsSchema


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.4
)


structured_llm = llm.with_structured_output(
    InterviewQuestionsSchema
)


def generate_interview(
    resume_data,
    jd_data,
    match_data
):

    prompt = f"""
    {INTERVIEW_PROMPT}

    CANDIDATE RESUME:
    -----------------
    {resume_data}
    -----------------

    JOB DESCRIPTION:
    -----------------
    {jd_data}
    -----------------

    MATCH ANALYSIS:
    -----------------
    {match_data}
    -----------------

    Generate a personalized interview.
    """

    result = structured_llm.invoke(prompt)

    return result