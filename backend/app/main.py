
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db
from app.routers import aptitude, ats, auth, dashboard, jobs, learning, technical

app = FastAPI(
    title="NextGen AI Career Navigator API",
    description="An intelligent career preparation and job recommendation platform",
    version="1.0.0"
)

# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register feature modules
app.include_router(auth.router)
app.include_router(aptitude.router)
app.include_router(ats.router)
app.include_router(dashboard.router)
app.include_router(jobs.router)
app.include_router(learning.router)
app.include_router(technical.router)

init_db()


@app.get("/")
def home():
    return {
        "message": "Welcome to NextGen AI Career Navigator!",
        "status": "Backend is running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "NextGen AI Career Navigator"
    }


@app.get("/api/v1/modules")
def get_modules():
    return {
        "modules": [
            "Resume Analyzer",
            "Aptitude Practice",
            "Technical Quizzes",
            "Coding Practice",
            "Mock Interviews",
            "Find Jobs",
            "Learning Paths",
        ]
    }
