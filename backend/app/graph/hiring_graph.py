from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.agents.resume_agent import analyze_resume
from app.agents.jd_agent import analyze_job_description
from app.agents.match_agent import match_candidate
from app.agents.evaluation_agent import evaluate_match
from app.agents.interview_agent import generate_interview


class HiringState(TypedDict, total=False):

    resume_text: str
    job_description: str

    resume_data: dict
    jd_data: dict
    match_data: dict
    evaluation_data: dict
    interview_data: dict


# ---------------------------------
# Resume Agent
# ---------------------------------

def resume_node(state: HiringState):

    resume_result = analyze_resume(
        state["resume_text"]
    )

    return {
        "resume_data": resume_result.model_dump()
    }


# ---------------------------------
# JD Agent
# ---------------------------------

def jd_node(state: HiringState):

    jd_result = analyze_job_description(
        state["job_description"]
    )

    return {
        "jd_data": jd_result.model_dump()
    }


# ---------------------------------
# Match Agent
# ---------------------------------

def match_node(state: HiringState):

    match_result = match_candidate(
        state["resume_data"],
        state["jd_data"]
    )

    return {
        "match_data": match_result.model_dump()
    }


# ---------------------------------
# Evaluation Agent
# ---------------------------------

def evaluation_node(state: HiringState):

    evaluation_result = evaluate_match(
        state["resume_data"],
        state["jd_data"],
        state["match_data"]
    )

    return {
        "evaluation_data": evaluation_result.model_dump()
    }


# ---------------------------------
# Interview Agent
# ---------------------------------

def interview_node(state: HiringState):

    interview_result = generate_interview(
        state["resume_data"],
        state["jd_data"],
        state["match_data"]
    )

    return {
        "interview_data": interview_result.model_dump()
    }


# ---------------------------------
# Create LangGraph
# ---------------------------------

builder = StateGraph(HiringState)


# ---------------------------------
# Add Nodes
# ---------------------------------

builder.add_node(
    "resume_agent",
    resume_node
)

builder.add_node(
    "jd_agent",
    jd_node
)

builder.add_node(
    "match_agent",
    match_node
)

builder.add_node(
    "evaluation_agent",
    evaluation_node
)

builder.add_node(
    "interview_agent",
    interview_node
)


# ---------------------------------
# Define Workflow
# ---------------------------------

# Resume and JD analysis don't depend on each other -> run in parallel.
# Match waits for both. Evaluation and interview only need the match
# result -> run in parallel, then finish.
#
#   START -> resume_agent ┐                  ┌> evaluation_agent ┐
#         -> jd_agent     ┘-> match_agent ---┤                   ├-> END
#                                            └> interview_agent  ┘

builder.add_edge(START, "resume_agent")
builder.add_edge(START, "jd_agent")

builder.add_edge(["resume_agent", "jd_agent"], "match_agent")

builder.add_edge("match_agent", "evaluation_agent")
builder.add_edge("match_agent", "interview_agent")

builder.add_edge("evaluation_agent", END)
builder.add_edge("interview_agent", END)


# ---------------------------------
# Compile Graph
# ---------------------------------

hiring_graph = builder.compile()