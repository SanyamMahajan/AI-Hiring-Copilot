import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.jd_prompt import JD_PROMPT
from app.schemas.jd_schema import JobDescriptionSchema

load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


structured_llm = llm.with_structured_output(
    JobDescriptionSchema
)


def analyze_job_description(jd_text: str) -> JobDescriptionSchema:

    prompt = f"""
    {JD_PROMPT}

    Job Description:
    -----------------
    {jd_text}
    -----------------
    """

    result = structured_llm.invoke(prompt)

    return result