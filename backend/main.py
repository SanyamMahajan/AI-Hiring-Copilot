from fastapi import FastAPI

app = FastAPI(
    title="AI Hiring Copilot",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "AI Hiring Copilot Backend Running 🚀"
    }