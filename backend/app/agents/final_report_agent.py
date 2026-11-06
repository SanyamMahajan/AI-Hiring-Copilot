import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.schemas.final_report_schema import FinalInterviewReport


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.1
)


structured_llm = llm.with_structured_output(
    FinalInterviewReport
)


def generate_final_report(
    candidate,
    job,
    match,
    answers
):

    prompt = f"""
You are a senior technical recruiter and hiring manager.

Your task is to produce a FINAL, EVIDENCE-BASED hiring assessment.

You MUST evaluate the candidate only from the information provided below.

==================================================
CANDIDATE
==================================================
{candidate}

==================================================
JOB DESCRIPTION
==================================================
{job}

==================================================
MATCH ANALYSIS
==================================================
{match}

==================================================
INTERVIEW ANSWERS
==================================================
{answers}

==================================================
SCORING
==================================================

Give every score from 0 to 100.

technical_score:
Evaluate actual technical understanding demonstrated in answers.

relevance_score:
Evaluate how directly the candidate's answers address the questions
and job requirements.

completeness_score:
Evaluate whether answers contain sufficient explanation, reasoning,
examples and important technical details.

communication_score:
Evaluate clarity, structure, confidence and ability to explain
technical concepts.

overall_score:
Calculate a balanced overall assessment using all four dimensions.

Do NOT give an artificially high score.

Use these general guidelines:

90-100 = Exceptional
80-89  = Strong
70-79  = Good
60-69  = Average
50-59  = Weak
0-49   = Poor

IMPORTANT:
A short, vague or incorrect answer should receive a low score.

Do not reward the candidate merely because the resume contains a skill.
The candidate must demonstrate understanding during the interview.

==================================================
STRENGTHS
==================================================

Provide 3-5 concrete strengths.

Each strength must be based on evidence from:
- resume
- job match
- interview answers

Do not write generic statements.

==================================================
WEAKNESSES
==================================================

Provide 3-5 concrete weaknesses.

Focus on actual deficiencies demonstrated during the interview.

==================================================
SKILL GAPS
==================================================

Identify important job requirements that the candidate:
- does not demonstrate
- appears weak in
- or is missing from the resume/interview

Do not invent skills that are irrelevant to the job.

==================================================
RECOMMENDATION
==================================================

Choose exactly ONE:

STRONG HIRE
HIRE
SHORTLIST
HOLD
REJECT

Use this logic:

STRONG HIRE:
Excellent technical performance and strong alignment.

HIRE:
Good technical performance with manageable weaknesses.

SHORTLIST:
Promising candidate but further evaluation is recommended.

HOLD:
Mixed performance or significant gaps.

REJECT:
Major technical or role-alignment deficiencies.

==================================================
SUMMARY
==================================================

Write a concise hiring-manager style summary.

Mention:
1. overall performance
2. strongest evidence
3. biggest concern
4. final recommendation

Do not invent experience.

Return ONLY the structured report.
"""

    result = structured_llm.invoke(prompt)

    return result