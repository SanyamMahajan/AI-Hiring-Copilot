import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.resume_prompt import RESUME_PROMPT
from app.schemas.resume_schema import ResumeSchema

load_dotenv()


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


# Force Gemini to return our Pydantic structure
structured_llm = llm.with_structured_output(ResumeSchema)


def analyze_resume(resume_text: str) -> ResumeSchema:
    """
    Analyze resume text using Gemini
    and return structured resume information.
    """

    prompt = f"""
    {RESUME_PROMPT}

    Candidate Resume:
    -----------------
    {resume_text}
    -----------------
    """

    result = structured_llm.invoke(prompt)

    return result