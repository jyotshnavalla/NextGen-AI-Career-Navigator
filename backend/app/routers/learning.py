from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db import (
    clear_learning_progress,
    get_learning_progress,
    get_resume_for_user,
    set_learning_progress,
)
from app.routers.auth import require_user_id

router = APIRouter(prefix="/api/v1/learning-paths", tags=["Learning Paths"])

LEARNING_PATHS = [
    {
        "id": "frontend-developer",
        "title": "Frontend Developer",
        "description": "Build accessible, responsive web applications from the fundamentals through React.",
        "role": "Frontend Developer",
        "skills": ["html", "css", "javascript", "typescript", "react"],
        "level": "Beginner to intermediate",
        "courses": [
            {
                "id": "mdn-web-basics",
                "title": "Getting started with the web",
                "provider": "MDN Web Docs",
                "description": "Learn how the web works and build a first simple website.",
                "skills": ["html", "css", "javascript"],
                "duration": "Self-paced",
                "level": "Beginner",
                "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started",
            },
            {
                "id": "javascript-info",
                "title": "The JavaScript language",
                "provider": "The Modern JavaScript Tutorial",
                "description": "Work through JavaScript fundamentals, browser APIs, and practical examples.",
                "skills": ["javascript"],
                "duration": "Self-paced",
                "level": "Beginner to intermediate",
                "url": "https://javascript.info/",
            },
            {
                "id": "react-learn",
                "title": "Learn React",
                "provider": "React",
                "description": "Build interactive interfaces with components, state, and hooks.",
                "skills": ["react", "javascript"],
                "duration": "Self-paced",
                "level": "Intermediate",
                "url": "https://react.dev/learn",
            },
        ],
    },
    {
        "id": "python-backend",
        "title": "Python Backend Developer",
        "description": "Learn Python, build APIs, and connect your services to a relational database.",
        "role": "Backend Developer",
        "skills": ["python", "fastapi", "sql", "rest api", "testing"],
        "level": "Beginner to intermediate",
        "courses": [
            {
                "id": "python-tutorial",
                "title": "The Python Tutorial",
                "provider": "Python.org",
                "description": "Learn Python syntax, data structures, modules, and error handling.",
                "skills": ["python"],
                "duration": "Self-paced",
                "level": "Beginner",
                "url": "https://docs.python.org/3/tutorial/",
            },
            {
                "id": "fastapi-tutorial",
                "title": "FastAPI Tutorial",
                "provider": "FastAPI",
                "description": "Create typed API endpoints, validate data, and document your service.",
                "skills": ["fastapi", "python", "rest api"],
                "duration": "Self-paced",
                "level": "Intermediate",
                "url": "https://fastapi.tiangolo.com/tutorial/",
            },
            {
                "id": "sqlbolt",
                "title": "Interactive SQL Lessons",
                "provider": "SQLBolt",
                "description": "Practice querying tables, joining data, and changing records.",
                "skills": ["sql"],
                "duration": "18 lessons",
                "level": "Beginner",
                "url": "https://sqlbolt.com/",
            },
        ],
    },
    {
        "id": "data-analyst",
        "title": "Data Analyst",
        "description": "Develop practical SQL, Python data-wrangling, and data storytelling skills.",
        "role": "Data Analyst",
        "skills": ["sql", "python", "pandas", "data analysis", "data visualization"],
        "level": "Beginner to intermediate",
        "courses": [
            {
                "id": "sqlbolt-analyst",
                "title": "Interactive SQL Lessons",
                "provider": "SQLBolt",
                "description": "Practice the SQL queries used to explore and summarize datasets.",
                "skills": ["sql"],
                "duration": "18 lessons",
                "level": "Beginner",
                "url": "https://sqlbolt.com/",
            },
            {
                "id": "kaggle-pandas",
                "title": "Pandas",
                "provider": "Kaggle Learn",
                "description": "Learn to inspect, select, and summarize tabular data with pandas.",
                "skills": ["python", "pandas", "data analysis"],
                "duration": "5 lessons",
                "level": "Beginner",
                "url": "https://www.kaggle.com/learn/pandas",
            },
            {
                "id": "powerbi-learning",
                "title": "Power BI learning paths",
                "provider": "Microsoft Learn",
                "description": "Explore data analysis, reports, and visualizations with Power BI.",
                "skills": ["data analysis", "data visualization", "power bi"],
                "duration": "Self-paced",
                "level": "Beginner to intermediate",
                "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/",
            },
        ],
    },
]

COURSE_IDS = {
    course["id"]
    for learning_path in LEARNING_PATHS
    for course in learning_path["courses"]
}


class ProgressUpdate(BaseModel):
    status: str


def _recommendation(path: dict, skills: List[str], target_roles: List[str]) -> dict:
    normalized_skills = {skill.strip().lower() for skill in skills}
    path_skills = {skill.lower() for skill in path["skills"]}
    matched_skills = sorted(normalized_skills & path_skills)
    missing_skills = sorted(path_skills - normalized_skills)
    target_match = any(
        path["role"].lower() in role.lower() or role.lower() in path["role"].lower()
        for role in target_roles
    )
    score = round(
        (len(matched_skills) / max(len(path_skills), 1)) * 80
        + (20 if target_match else 0)
    )
    return {
        "match_score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "recommendation_reason": (
            f"Build on your {', '.join(matched_skills[:3])} skills and learn "
            f"{', '.join(missing_skills[:3]) or 'the next skills for this role'}."
            if matched_skills or missing_skills
            else "A structured starting point for this career path."
        ),
    }


@router.get("")
def list_learning_paths(user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(user_id) or {}
    skills = profile.get("skills", [])
    target_roles = profile.get("target_roles", [])
    progress = get_learning_progress(user_id)

    learning_paths = []
    for path in LEARNING_PATHS:
        recommendation = _recommendation(path, skills, target_roles)
        courses = []
        for course in path["courses"]:
            courses.append({
                **course,
                "progress": progress.get(
                    course["id"],
                    {"status": "not_started", "updated_at": None},
                ),
            })
        completed_count = sum(
            course["progress"]["status"] == "completed" for course in courses
        )
        learning_paths.append({
            **path,
            **recommendation,
            "completed_courses": completed_count,
            "total_courses": len(courses),
            "progress_percent": round(completed_count / len(courses) * 100),
            "courses": courses,
        })

    learning_paths.sort(key=lambda item: item["match_score"], reverse=True)
    return {
        "learning_paths": learning_paths,
        "has_resume_profile": bool(profile),
    }


@router.put("/progress/{course_id}")
def update_course_progress(
    course_id: str,
    payload: ProgressUpdate,
    user_id: str = Depends(require_user_id),
):
    if course_id not in COURSE_IDS:
        raise HTTPException(status_code=404, detail="Course not found.")
    if payload.status not in {"in_progress", "completed"}:
        raise HTTPException(
            status_code=400,
            detail="Status must be in_progress or completed.",
        )
    return set_learning_progress(user_id, course_id, payload.status)


@router.delete("/progress/{course_id}")
def reset_course_progress(
    course_id: str,
    user_id: str = Depends(require_user_id),
):
    if course_id not in COURSE_IDS:
        raise HTTPException(status_code=404, detail="Course not found.")
    clear_learning_progress(user_id, course_id)
    return {"course_id": course_id, "status": "not_started"}
