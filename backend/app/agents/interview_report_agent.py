import os
from typing import List

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.prompts.interview_report_prompt import (
    INTERVIEW_REPORT_PROMPT
)

from app.schemas.interview_report_schema import (
    InterviewReportSchema
)


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


structured_llm = llm.with_structured_output(
    InterviewReportSchema
)


def calculate_average(scores: List[float]) -> float:

    if not scores:
        return 0.0

    return round(
        sum(scores) / len(scores),
        1
    )


def calculate_recommendation(
    overall_score: float,
    technical_score: float
) -> str:

    if (
        overall_score >= 7.5
        and technical_score >= 7.0
    ):
        return "SHORTLIST"

    if (
        overall_score >= 5.5
        and technical_score >= 5.0
    ):
        return "HOLD"

    return "REJECT"


def generate_interview_report(
    candidate_data,
    job_data,
    match_data,
    interview_answers
):

    # =====================================================
    # 1. Extract individual scores
    # =====================================================

    technical_scores = []
    problem_solving_scores = []
    communication_scores = []
    relevance_scores = []
    completeness_scores = []
    overall_scores = []


    for answer in interview_answers:

        evaluation = answer.get(
            "evaluation",
            {}
        )

        technical_scores.append(
            evaluation.get(
                "technical_score",
                0
            )
        )

        problem_solving_scores.append(
            evaluation.get(
                "problem_solving_score",
                0
            )
        )

        communication_scores.append(
            evaluation.get(
                "communication_score",
                0
            )
        )

        relevance_scores.append(
            evaluation.get(
                "relevance_score",
                0
            )
        )

        completeness_scores.append(
            evaluation.get(
                "completeness_score",
                0
            )
        )

        overall_scores.append(
            evaluation.get(
                "overall_score",
                0
            )
        )


    # =====================================================
    # 2. Calculate final averages
    # =====================================================

    technical_score = calculate_average(
        technical_scores
    )

    problem_solving_score = calculate_average(
        problem_solving_scores
    )

    communication_score = calculate_average(
        communication_scores
    )

    relevance_score = calculate_average(
        relevance_scores
    )

    completeness_score = calculate_average(
        completeness_scores
    )

    overall_score = calculate_average(
        overall_scores
    )


    # =====================================================
    # 3. Calculate recommendation
    # =====================================================

    recommendation = calculate_recommendation(
        overall_score=overall_score,
        technical_score=technical_score
    )


    # =====================================================
    # 4. Ask Gemini only for qualitative analysis
    # =====================================================

    prompt = f"""
{INTERVIEW_REPORT_PROMPT}

==================================================
CANDIDATE
==================================================
{candidate_data}

==================================================
JOB DESCRIPTION
==================================================
{job_data}

==================================================
MATCH ANALYSIS
==================================================
{match_data}

==================================================
INTERVIEW ANSWERS
==================================================
{interview_answers}

==================================================
CALCULATED INTERVIEW SCORES
==================================================

Technical Score:
{technical_score}/10

Problem Solving Score:
{problem_solving_score}/10

Communication Score:
{communication_score}/10

Relevance Score:
{relevance_score}/10

Completeness Score:
{completeness_score}/10

Overall Score:
{overall_score}/10

==================================================
BACKEND RECOMMENDATION
==================================================

{recommendation}

==================================================
IMPORTANT
==================================================

The numerical scores above were calculated by the backend.

Do NOT change them.

The recommendation was calculated by the backend.

Do NOT change it.

Generate only the qualitative parts of the final report:

1. Strengths
2. Weaknesses
3. Skill gaps
4. Executive summary

Base everything only on the provided candidate,
job description and interview answers.

Do not invent experience.

Return the structured final report.
"""


    # =====================================================
    # 5. Generate qualitative report
    # =====================================================

    result = structured_llm.invoke(
        prompt
    )


    # =====================================================
    # 6. Override LLM numerical fields
    # =====================================================

    report_data = result.model_dump()

    report_data["overall_score"] = (
        overall_score
    )

    report_data["technical_score"] = (
        technical_score
    )

    report_data["problem_solving_score"] = (
        problem_solving_score
    )

    report_data["communication_score"] = (
        communication_score
    )

    report_data["relevance_score"] = (
        relevance_score
    )

    report_data["completeness_score"] = (
        completeness_score
    )

    report_data["recommendation"] = (
        recommendation
    )


    return InterviewReportSchema(
        **report_data
    )