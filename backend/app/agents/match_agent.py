import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.match_prompt import MATCH_PROMPT
from app.schemas.match_schema import MatchResultSchema

load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


structured_llm = llm.with_structured_output(
    MatchResultSchema
)


def match_candidate(resume_data, jd_data):

    prompt = f"""
    {MATCH_PROMPT}

    CANDIDATE RESUME:
    -----------------
    {resume_data}
    -----------------

    JOB DESCRIPTION:
    -----------------
    {jd_data}
    -----------------

    Now compare the candidate against the job.
    """

    result = structured_llm.invoke(prompt)

    return result