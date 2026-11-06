from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.resume_routes import router as resume_router
from app.routes.jd_routes import router as jd_router
from app.routes.match_routes import router as match_router
from app.routes.hiring_routes import router as hiring_router
from app.routes.interview_routes import router as interview_router
from app.routes.report_routes import router as report_router


# =========================================================
# CREATE FASTAPI APP
# =========================================================

app = FastAPI(
    title="AI Hiring Copilot",
    version="1.0.0"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# ROUTES
# =========================================================

app.include_router(resume_router)
app.include_router(jd_router)
app.include_router(match_router)
app.include_router(hiring_router)
app.include_router(interview_router)
app.include_router(report_router)


# =========================================================
# ROOT
# =========================================================

@app.get("/")
def home():
    return {
        "message": "AI Hiring Copilot Backend Running"
    }