from app.agents.answer_evaluation_agent import evaluate_answer


question = """
How would you approach building a REST API using FastAPI?
"""


expected_topics = [
    "FastAPI",
    "Pydantic",
    "request validation",
    "routes",
    "async/await"
]


candidate_answer = """
FastAPI is a Python framework used for building APIs.
I would create API routes using FastAPI and use Pydantic
models for validating request data. I can also use async
functions when the application performs asynchronous operations.
"""


resume_data = {
    "skills": [
        "Python",
        "REST APIs",
        "Node.js",
        "Express.js"
    ]
}


jd_data = {
    "job_title": "Software Engineer",
    "required_skills": [
        "REST APIs"
    ],
    "frameworks": [
        "FastAPI"
    ]
}


result = evaluate_answer(
    question,
    expected_topics,
    candidate_answer,
    resume_data,
    jd_data
)


print(result.model_dump())