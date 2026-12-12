from datetime import date, timedelta
from typing import Any, Dict, List

from fastapi import APIRouter, Depends

from app.db import get_learning_progress, get_quiz_activity, get_resume_for_user
from app.routers.auth import require_user_id
from app.routers.learning import LEARNING_PATHS, _recommendation

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])

LEARNING_AREAS = [
    {
        "title": "Aptitude Practice",
        "description": "Quantitative, logical and verbal reasoning",
        "category": "aptitude",
    },
    {
        "title": "Technical Quizzes",
        "description": "Java, Python, SQL, DBMS and more",
        "category": "technical",
    },
    {
        "title": "Coding Practice",
        "description": "DSA problems and coding assessments",
        "category": "coding",
    },
    {
        "title": "Mock Interviews",
        "description": "Practice HR and technical interviews",
        "category": "interview",
    },
]


def _learning_streak(activity_dates: List[str]) -> int:
    active_days = set(activity_dates)
    today = date.today()
    current_day = today if today.isoformat() in active_days else today - timedelta(days=1)
    streak = 0
    while current_day.isoformat() in active_days:
        streak += 1
        current_day -= timedelta(days=1)
    return streak


def _profile_completeness(profile: Dict[str, Any]) -> int:
    fields = [
        profile.get("name") and profile["name"] != "Career Candidate",
        profile.get("email"),
        profile.get("phone"),
        profile.get("skills"),
        profile.get("education"),
        profile.get("projects"),
        profile.get("certifications"),
        profile.get("target_roles"),
    ]
    return round(sum(bool(field) for field in fields) / len(fields) * 100)


def _recommendations(
    profile: Dict[str, Any],
    recommended_path: Dict[str, Any] | None,
    quiz_attempts: int,
) -> List[Dict[str, str]]:
    recommendations: List[Dict[str, str]] = []
    if not profile:
        recommendations.append({
            "title": "Upload your resume",
            "detail": "Add your resume to extract skills, experience, and career targets for personalized recommendations.",
            "module": "Resume Analyzer",
        })
    elif recommended_path and recommended_path["missing_skills"]:
        skill = recommended_path["missing_skills"][0]
        recommendations.append({
            "title": f"Build your {skill} skills",
            "detail": f"Your resume points toward {recommended_path['role']}. Start the {recommended_path['title']} learning path to close a skill gap.",
            "module": "Learning Paths",
        })
    else:
        recommendations.append({
            "title": "Explore roles that fit your profile",
            "detail": "Review job matches based on the skills and experience in your uploaded resume.",
            "module": "Find Jobs",
        })

    recommendations.append({
        "title": "Take a 10-question aptitude quiz" if not quiz_attempts else "Continue aptitude practice",
        "detail": "Complete a quiz to record your score, practice count, and tracked study time."
        if not quiz_attempts else "Your quiz attempts and accuracy update this dashboard automatically.",
        "module": "Aptitude Practice",
    })

    if recommended_path:
        completed_courses = recommended_path.get("completed_courses", 0)
        total_courses = recommended_path.get("total_courses", 0)
        recommendations.append({
            "title": f"Follow the {recommended_path['title']} path",
            "detail": f"{completed_courses} of {total_courses} courses completed.",
            "module": "Learning Paths",
        })
    elif profile:
        recommendations.append({
            "title": "Explore learning paths",
            "detail": "Compare structured courses for frontend, backend, and data analyst roles.",
            "module": "Learning Paths",
        })

    return recommendations[:3]


@router.get("/summary")
def get_dashboard_summary(user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(user_id) or {}
    quiz_activity = get_quiz_activity(user_id)
    progress = get_learning_progress(user_id)

    path_recommendations = []
    if profile:
        for path in LEARNING_PATHS:
            recommendation = _recommendation(
                path,
                profile.get("skills", []),
                profile.get("target_roles", []),
            )
            path_entry = {
                **path,
                **recommendation,
                "completed_courses": 0,
                "total_courses": len(path["courses"]),
            }
            path_recommendations.append(path_entry)

        for item in path_recommendations:
            item["completed_courses"] = sum(
                progress.get(course["id"], {}).get("status") == "completed"
                for course in next(
                    path["courses"]
                    for path in LEARNING_PATHS
                    if path["id"] == item["id"]
                )
            )
            item["progress_percent"] = round(
                item["completed_courses"] / item["total_courses"] * 100
            ) if item["total_courses"] else 0

        path_recommendations.sort(
            key=lambda item: item["match_score"],
            reverse=True,
        )

    best_path = path_recommendations[0] if path_recommendations else None
    all_courses = [
        course
        for path in LEARNING_PATHS
        for course in path["courses"]
    ]
    completed_courses = sum(
        progress.get(course["id"], {}).get("status") == "completed"
        for course in all_courses
    )
    learning_progress_percent = round(
        completed_courses / len(all_courses) * 100
    ) if all_courses else 0

    readiness_breakdown = None
    readiness_score = None
    if profile:
        profile_score = _profile_completeness(profile)
        skill_score = best_path["match_score"] if best_path else 0
        readiness_score = round(
            profile_score * 0.4
            + skill_score * 0.4
            + learning_progress_percent * 0.2
        )
        readiness_breakdown = {
            "resume_completeness": profile_score,
            "target_role_skill_fit": skill_score,
            "learning_progress": learning_progress_percent,
            "method": "Weighted estimate: resume completeness 40%, target-role skill fit 40%, and completed learning-path courses 20%.",
        }

    learning_areas = []
    accuracy = quiz_activity["aptitude_accuracy"]
    for area in LEARNING_AREAS:
        if area["category"] == "aptitude":
            learning_areas.append({
                **area,
                "progress": accuracy,
                "note": (
                    f"{accuracy}% accuracy across {quiz_activity['questions_practiced']} practiced questions"
                    if quiz_activity["attempts"]
                    else "No quiz attempts recorded yet"
                ),
            })
        else:
            learning_areas.append({
                **area,
                "progress": 0,
                "note": "No activity tracking is available yet",
            })

    return {
        "profile": profile or None,
        "metrics": {
            "career_readiness_score": readiness_score,
            "readiness_breakdown": readiness_breakdown,
            "questions_practiced": quiz_activity["questions_practiced"],
            "quiz_attempts": quiz_activity["attempts"],
            "aptitude_accuracy": accuracy,
            "learning_streak_days": _learning_streak(
                quiz_activity["activity_dates"]
            ),
            "study_seconds": quiz_activity["study_seconds"],
        },
        "learning_areas": learning_areas,
        "recommended_next_steps": _recommendations(
            profile,
            best_path,
            quiz_activity["attempts"],
        ),
    }
