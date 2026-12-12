import json
import math
import os
import re
from collections import Counter
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.db import (
    add_application_for_user,
    delete_resume_for_user,
    get_applications_for_user,
    get_resume_for_user,
    get_saved_jobs_for_user,
    remove_saved_job_for_user,
    save_job_for_user,
    save_resume_for_user,
    update_application_for_user,
)
from app.routers.auth import require_user_id

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None

try:
    from docx import Document
except ImportError:  # pragma: no cover
    Document = None


router = APIRouter(prefix="/api/v1", tags=["Jobs & Resume"])

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
PROFILE_PATH = DATA_DIR / "candidate_profiles.json"
SAVED_JOBS_PATH = DATA_DIR / "saved_jobs.json"
APPLICATIONS_PATH = DATA_DIR / "applications.json"

COMMON_SKILLS = [
    "python", "javascript", "typescript", "react", "node", "sql", "postgresql",
    "fastapi", "flask", "django", "java", "c++", "c#", "aws", "azure",
    "docker", "kubernetes", "machine learning", "data analysis", "excel",
    "power bi", "tableau", "mongodb", "redis", "html", "css", "tailwind",
    "rest api", "api design", "system design", "git", "ci/cd", "testing",
    "problem solving", "communication", "leadership", "sql", "data structures",
    "algorithms", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
    "spark", "etl"
]

JOB_SAMPLE = [
    {
        "id": "job-001",
        "title": "Software Engineer - Python",
        "company": "Astra Labs",
        "location": "Bengaluru, India",
        "work_mode": "Hybrid",
        "job_type": "Full-time",
        "experience": "0-2 years",
        "salary": "₹12-18 LPA",
        "source": "Greenhouse",
        "application_url": "https://boards.greenhouse.io/",
        "description": "Develop Python backend services, design REST APIs, improve system reliability and work with SQL and cloud deployment workflows.",
        "required_skills": ["python", "fastapi", "sql", "rest api", "git"],
        "preferred_skills": ["docker", "aws"],
        "education": "B.Tech / BE or equivalent",
        "category": "Best Matches",
        "posted_at": "2026-11-13",
    },
    {
        "id": "job-002",
        "title": "Frontend Engineer",
        "company": "PixelForge",
        "location": "Remote",
        "work_mode": "Remote",
        "job_type": "Full-time",
        "experience": "1-3 years",
        "salary": "₹10-16 LPA",
        "source": "Lever",
        "application_url": "https://jobs.lever.co/",
        "description": "Build responsive React and TypeScript interfaces, collaborate with designers and backend engineers, and improve performance for enterprise customers.",
        "required_skills": ["react", "typescript", "javascript", "html", "css"],
        "preferred_skills": ["tailwind", "rest api"],
        "education": "B.E. / B.Tech",
        "category": "Jobs Matching Your Skills",
        "posted_at": "2026-11-09",
    },
    {
        "id": "job-003",
        "title": "Junior Data Analyst",
        "company": "InsightIQ",
        "location": "Pune, India",
        "work_mode": "On-site",
        "job_type": "Full-time",
        "experience": "0-1 years",
        "salary": "₹7-12 LPA",
        "source": "Adzuna",
        "application_url": "https://www.adzuna.com/",
        "description": "Analyze trends, create dashboards, and support business decisions using SQL, Excel, data cleaning and stakeholder communication skills.",
        "required_skills": ["sql", "excel", "data analysis", "power bi"],
        "preferred_skills": ["python", "tableau"],
        "education": "Bachelor's degree",
        "category": "Entry-Level Opportunities",
        "posted_at": "2026-11-12",
    },
    {
        "id": "job-004",
        "title": "Full Stack Developer",
        "company": "OrbitWorks",
        "location": "Hyderabad, India",
        "work_mode": "Hybrid",
        "job_type": "Full-time",
        "experience": "1-3 years",
        "salary": "₹14-22 LPA",
        "source": "Greenhouse",
        "application_url": "https://boards.greenhouse.io/",
        "description": "Work across frontend and backend systems, build APIs, integrate databases, and own product features from design to deployment.",
        "required_skills": ["react", "node", "sql", "rest api", "git"],
        "preferred_skills": ["typescript", "docker"],
        "education": "B.Tech / BE",
        "category": "Jobs Matching Your Skills",
        "posted_at": "2026-11-07",
    },
    {
        "id": "job-005",
        "title": "Data Science Intern",
        "company": "Nexa AI",
        "location": "Remote",
        "work_mode": "Remote",
        "job_type": "Internship",
        "experience": "0-1 years",
        "salary": "₹20k-40k / month",
        "source": "Remotive",
        "application_url": "https://remotive.com/remote-jobs",
        "description": "Work on dataset preparation, model evaluation, feature engineering and dashboard storytelling for business intelligence use cases.",
        "required_skills": ["python", "machine learning", "pandas", "numpy"],
        "preferred_skills": ["scikit-learn", "sql"],
        "education": "B.Tech, B.E. or equivalent",
        "category": "Internship Opportunities",
        "posted_at": "2026-11-11",
    },
    {
        "id": "job-006",
        "title": "Junior Software Developer",
        "company": "ScopeStack",
        "location": "Chennai, India",
        "work_mode": "On-site",
        "job_type": "Full-time",
        "experience": "0-2 years",
        "salary": "₹8-14 LPA",
        "source": "Lever",
        "application_url": "https://jobs.lever.co/",
        "description": "Develop internal tools, support product features, and write maintainable backend logic with testing and documentation best practices.",
        "required_skills": ["python", "java", "sql", "git"],
        "preferred_skills": ["docker", "aws"],
        "education": "Graduate degree",
        "category": "Fresher Jobs",
        "posted_at": "2026-11-10",
    },
    {
        "id": "job-007",
        "title": "Machine Learning Engineer",
        "company": "VectorGraph",
        "location": "Remote",
        "work_mode": "Remote",
        "job_type": "Full-time",
        "experience": "1-4 years",
        "salary": "₹18-30 LPA",
        "source": "Workable",
        "application_url": "https://jobs.workable.com/",
        "description": "Train, evaluate and deploy ML pipelines for recommendation systems and forecasting. Use Python, scikit-learn and cloud tooling to operationalize models.",
        "required_skills": ["python", "machine learning", "scikit-learn", "sql"],
        "preferred_skills": ["pytorch", "aws"],
        "education": "Master's or B.Tech + experience",
        "category": "Jobs Matching Your Projects",
        "posted_at": "2026-11-08",
    },
    {
        "id": "job-008",
        "title": "QA Engineer",
        "company": "CoreSprint",
        "location": "Noida, India",
        "work_mode": "Hybrid",
        "job_type": "Full-time",
        "experience": "0-2 years",
        "salary": "₹8-13 LPA",
        "source": "Greenhouse",
        "application_url": "https://boards.greenhouse.io/",
        "description": "Write test cases, perform functional validation, build end-to-end test flow coverage, and document defects for release quality.",
        "required_skills": ["testing", "python", "sql"],
        "preferred_skills": ["java", "ci/cd"],
        "education": "Bachelor's degree",
        "category": "Entry-Level Opportunities",
        "posted_at": "2026-11-14",
    },
    {
        "id": "job-009",
        "title": "Business Analyst",
        "company": "Mosaic Consulting",
        "location": "Mumbai, India",
        "work_mode": "Hybrid",
        "job_type": "Full-time",
        "experience": "1-3 years",
        "salary": "₹9-15 LPA",
        "source": "Adzuna",
        "application_url": "https://boards.greenhouse.io/",
        "description": "Translate business requirements into product decisions, prepare reports, and evaluate process performance using SQL and dashboards.",
        "required_skills": ["sql", "data analysis", "excel", "communication"],
        "preferred_skills": ["power bi", "python"],
        "education": "Bachelor's degree",
        "category": "Jobs Matching Your Education",
        "posted_at": "2026-11-06",
    },
    {
        "id": "job-010",
        "title": "DevOps Engineer",
        "company": "FlowPilot",
        "location": "Remote",
        "work_mode": "Remote",
        "job_type": "Full-time",
        "experience": "1-3 years",
        "salary": "₹16-24 LPA",
        "source": "Lever",
        "application_url": "https://jobs.lever.co/",
        "description": "Manage deployment pipelines, cloud automation, container lifecycle, and monitoring infrastructure for production applications.",
        "required_skills": ["aws", "docker", "kubernetes", "ci/cd", "linux"],
        "preferred_skills": ["python", "bash"],
        "education": "B.Tech / BE",
        "category": "Jobs with Skills You Can Learn",
        "posted_at": "2026-11-05",
    },
    {
        "id": "job-011",
        "title": "Product Analyst",
        "company": "RouteMap",
        "location": "Bengaluru, India",
        "work_mode": "Hybrid",
        "job_type": "Full-time",
        "experience": "0-2 years",
        "salary": "₹9-17 LPA",
        "source": "Remotive",
        "application_url": "https://www.adzuna.com/",
        "description": "Work with product teams to analyze usage patterns, define metrics, and produce recommendations for roadmap planning and retention.",
        "required_skills": ["data analysis", "sql", "communication", "excel"],
        "preferred_skills": ["python", "tableau"],
        "education": "Bachelor's degree",
        "category": "Recently Added Opportunities",
        "posted_at": "2026-11-15",
    },
    {
        "id": "job-012",
        "title": "API Engineer",
        "company": "EngineX",
        "location": "Remote",
        "work_mode": "Remote",
        "job_type": "Full-time",
        "experience": "1-3 years",
        "salary": "₹13-20 LPA",
        "source": "Greenhouse",
        "application_url": "https://remotive.com/remote-jobs",
        "description": "Design, document and secure APIs for partner and internal integrations with strong database, authentication, and observability considerations.",
        "required_skills": ["rest api", "python", "sql", "system design"],
        "preferred_skills": ["fastapi", "aws"],
        "education": "B.Tech / BE",
        "category": "Best Matches",
        "posted_at": "2026-11-04",
    },
]


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        return default


def _get_user_key(user_id: str) -> str:
    return user_id


def _read_resume_text(file: UploadFile) -> str:
    file_bytes = file.file.read()
    if file.content_type == "application/pdf" or file.filename.lower().endswith(".pdf"):
        if PdfReader is not None:
            try:
                reader = PdfReader(BytesIO(file_bytes))
                pages = [page.extract_text() or "" for page in reader.pages]
                return "\n".join(pages)
            except Exception:
                pass
    if file.filename.lower().endswith(".docx") or file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        if Document is not None:
            try:
                doc = Document(BytesIO(file_bytes))
                return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip())
            except Exception:
                pass
    try:
        return file_bytes.decode("utf-8", errors="ignore")
    except Exception:
        return file_bytes.decode("latin-1", errors="ignore")


def _normalize_skill(skill: str) -> str:
    return re.sub(r"[^a-z0-9+\-/ ]", "", skill.lower().strip())


def _extract_name(text: str) -> str:
    for line in text.splitlines():
        candidate = " ".join(line.strip().split())
        if 2 <= len(candidate.split()) <= 4 and not re.search(r"@|\d{3,}", candidate):
            return candidate.title()
    return "Career Candidate"


def _extract_email(text: str) -> Optional[str]:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else None


def _extract_phone(text: str) -> Optional[str]:
    match = re.search(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)\d{3}[-.\s]?\d{4}", text)
    return match.group(0).strip() if match else None


def _extract_skills(text: str) -> List[str]:
    lowered = text.lower()
    skills_found = []
    for skill in COMMON_SKILLS:
        if skill in lowered:
            skills_found.append(skill)
    skills_found.extend(
        match.group(0).lower()
        for match in re.finditer(r"(?:Python|JavaScript|TypeScript|React|Node|SQL|FastAPI|MongoDB|AWS|Azure|Docker|Kubernetes|Java|C\+\+|C#|Git|Tableau|Power BI|Pandas|NumPy|Scikit-Learn|Machine Learning|REST API|Tailwind|HTML|CSS)", text, flags=re.I)
    )
    ordered = []
    seen = set()
    for skill in skills_found:
        normalized = _normalize_skill(skill)
        if normalized and normalized not in seen:
            ordered.append(normalized)
            seen.add(normalized)
    return ordered[:12]


def _extract_education(text: str) -> List[str]:
    patterns = [
        r"B\.?Tech(?:\s+\w+)?", r"B\.E\.?", r"M\.Tech", r"MCA", r"B\.Sc\.?(?:\s+\w+)?",
        r"Bachelor(?:'s)?(?:\s+\w+)?", r"Master(?:'s)?(?:\s+\w+)?", r"Diploma(?:\s+\w+)?"
    ]
    found = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.I):
            value = match.group(0).strip()
            if value not in found:
                found.append(value)
    return found[:8]


def _extract_experience_years(text: str) -> float:
    year_matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)", text, flags=re.I)
    months = re.findall(r"(\d+(?:\.\d+)?)\s*(?:months?|mos?)", text, flags=re.I)
    if year_matches:
        return float(max(float(match) for match in year_matches))
    if months:
        return float(max(float(match) for match in months)) / 12.0
    return 0.0


def _extract_projects(text: str) -> List[str]:
    projects = []
    for line in re.split(r"\n+", text):
        stripped = line.strip()
        if re.search(r"project|portfolio|title", stripped, flags=re.I) or len(stripped.split()) > 3:
            if re.search(r"project|portfolio", stripped, flags=re.I):
                projects.append(stripped)
    return projects[:5]


def _extract_certifications(text: str) -> List[str]:
    certs = [
        "AWS Certified Cloud Practitioner",
        "Microsoft Azure Fundamentals",
        "Google Cloud Associate",
        "Oracle Certified Associate",
        "Meta Front-End Developer",
        "Cisco Certified",
    ]
    found = []
    for cert in certs:
        if cert.lower() in text.lower():
            found.append(cert)
    return found[:5]


def _build_candidate_profile(text: str) -> Dict[str, Any]:
    profile = {
        "name": _extract_name(text),
        "email": _extract_email(text),
        "phone": _extract_phone(text),
        "skills": _extract_skills(text),
        "education": _extract_education(text),
        "experience_years": _extract_experience_years(text),
        "projects": _extract_projects(text),
        "certifications": _extract_certifications(text),
        "target_roles": ["Software Engineer", "Data Analyst", "Frontend Developer"] if "python" in text.lower() else ["Software Engineer", "Full Stack Developer"],
        "preferred_locations": ["Bengaluru", "Remote"],
        "summary": text[:500],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    return profile


def _compute_text_similarity(candidate_text: str, job_text: str) -> float:
    corpus = [candidate_text, job_text]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), lowercase=True)
    matrix = vectorizer.fit_transform(corpus)
    sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return float(sim if not math.isnan(sim) else 0.0)


def _job_score(candidate: Dict[str, Any], job: Dict[str, Any]) -> Dict[str, Any]:
    candidate_skills = set(skill.lower() for skill in candidate.get("skills", []))
    job_skills = {skill.lower() for skill in job.get("required_skills", [])}
    intersection = sorted(candidate_skills & job_skills)
    matching_skills = intersection
    missing_skills = sorted(job_skills - candidate_skills)
    skill_coverage = len(intersection) / max(len(job_skills), 1)

    experience_requirement = 0.0
    requirement_text = job.get("experience", "0-1 years")
    match = re.search(r"(\d+(?:\.\d+)?)\s*[-–]?\s*(\d+(?:\.\d+)?)?", requirement_text)
    if match:
        try:
            start = float(match.group(1))
            end = float(match.group(2)) if match.group(2) else start
            experience_requirement = max(start, end)
        except ValueError:
            experience_requirement = 0.0
    candidate_experience = float(candidate.get("experience_years", 0.0) or 0.0)
    experience_score = 1.0 if candidate_experience >= experience_requirement else min(candidate_experience / max(experience_requirement, 1), 1.0)

    role_score = 0.5
    if any(role.lower() in job.get("title", "").lower() for role in candidate.get("target_roles", [])):
        role_score = 1.0

    education_match = 1.0
    if job.get("education") and candidate.get("education"):
        job_school = job.get("education", "").lower()
        edu_text = " ".join(candidate.get("education", [])).lower()
        if job_school not in edu_text and "bachelor" in job_school and "bachelor" not in edu_text:
            education_match = 0.6

    candidate_text = " ".join(
        list(candidate.get("skills", []))
        + list(candidate.get("target_roles", []))
        + list(candidate.get("education", []))
    )
    job_text = " ".join(
        list(job.get("required_skills", []))
        + [job.get("title", "")]
        + [job.get("description", "")]
    )
    text_similarity = _compute_text_similarity(candidate_text, job_text)

    final_score = (
        skill_coverage * 40
        + text_similarity * 25
        + experience_score * 15
        + education_match * 10
        + role_score * 10
    )

    return {
        "job_id": job.get("id"),
        "match_score": round(final_score, 2),
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "why_recommended": (
            f"This role matches your {', '.join(matching_skills[:3]) or 'core skills'} and aligns with your career profile."
            if matching_skills else "This role is a good stretch opportunity to build missing skill areas."
        ),
        "experience_score": round(experience_score * 100, 2),
        "text_similarity": round(text_similarity * 100, 2),
        "role_match": round(role_score * 100, 2),
        "education_match": round(education_match * 100, 2),
        "skill_coverage": round(skill_coverage * 100, 2),
    }


def _get_profile_store() -> Dict[str, Dict[str, Any]]:
    return _load_json(PROFILE_PATH, {})


def _get_saved_jobs_store() -> Dict[str, List[str]]:
    return _load_json(SAVED_JOBS_PATH, {})


def _get_applications_store() -> Dict[str, List[Dict[str, Any]]]:
    return _load_json(APPLICATIONS_PATH, {})


class ResumeUploadResponse(BaseModel):
    message: str
    profile: Dict[str, Any]


@router.post("/resume/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    user_id: str = Depends(require_user_id),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Resume file is required.")

    filename = file.filename.lower()
    allowed = filename.endswith(".pdf") or filename.endswith(".docx") or filename.endswith(".txt")
    if not allowed:
        raise HTTPException(status_code=400, detail="Unsupported file format. Upload PDF, DOCX or TXT.")

    resume_text = _read_resume_text(file)
    profile = _build_candidate_profile(resume_text)
    profile["source_file"] = file.filename
    profile["uploaded_at"] = datetime.now(timezone.utc).isoformat()

    saved_profile = save_resume_for_user(_get_user_key(user_id), profile, file.filename)
    return ResumeUploadResponse(message="Resume uploaded and analyzed successfully.", profile=saved_profile)


@router.get("/resume/profile")
async def get_resume_profile(user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(_get_user_key(user_id))
    if not profile:
        raise HTTPException(status_code=404, detail="No resume uploaded yet.")
    return profile


@router.get("/resume/current")
async def get_current_resume(user_id: str = Depends(require_user_id)):
    return await get_resume_profile(user_id=user_id)


@router.delete("/resume/current")
async def delete_resume(user_id: str = Depends(require_user_id)):
    key = _get_user_key(user_id)
    if not delete_resume_for_user(key):
        raise HTTPException(status_code=404, detail="No resume to remove.")
    return {"message": "Resume removed successfully."}


@router.get("/jobs/sources")
async def get_job_sources():
    return {
        "sources": [
            {"name": "Greenhouse", "status": "public_board"},
            {"name": "Lever", "status": "public_board"},
            {"name": "Adzuna", "status": "public_board"},
            {"name": "Remotive", "status": "public_board"},
        ]
    }


@router.get("/jobs")
async def get_jobs(
    search: Optional[str] = Query(default=None, alias="q"),
    location: Optional[str] = None,
    work_mode: Optional[str] = None,
    job_type: Optional[str] = None,
    min_score: Optional[int] = Query(default=0, alias="minScore"),
    sort: Optional[str] = "best-match",
    user_id: str = Depends(require_user_id),
):
    try:
        if hasattr(min_score, "default"):
            min_score_value = float(min_score.default or 0)
        else:
            min_score_value = float(min_score if min_score is not None else 0)
    except (TypeError, ValueError):
        min_score_value = 0.0

    profile = get_resume_for_user(_get_user_key(user_id))
    jobs = [dict(job) for job in JOB_SAMPLE]

    if profile:
        scored_jobs = []
        for job in jobs:
            score = _job_score(profile, job)
            combined = {**job, **score}
            combined["match_score"] = score["match_score"]
            combined["category"] = job.get("category", "Best Matches")
            combined["source"] = job.get("source", "Sample")
            combined["source_type"] = "sample"
            if combined["match_score"] >= min_score_value:
                scored_jobs.append(combined)
        jobs = sorted(scored_jobs, key=lambda item: item["match_score"], reverse=True)
    else:
        jobs = [
            {**job, "match_score": 0.0, "matching_skills": [], "missing_skills": [], "why_recommended": "Upload a resume to enable matched recommendations."}
            for job in jobs
        ]

    if hasattr(search, "default"):
        search = search.default

    if search:
        search = str(search).lower()
        jobs = [job for job in jobs if search in job.get("title", "").lower() or search in job.get("company", "").lower() or search in job.get("description", "").lower()]

    if hasattr(location, "default"):
        location = location.default
    if location and str(location).lower() != "all":
        jobs = [job for job in jobs if str(location).lower() in job.get("location", "").lower()]

    if hasattr(work_mode, "default"):
        work_mode = work_mode.default
    if work_mode and str(work_mode).lower() != "all":
        jobs = [job for job in jobs if str(work_mode).lower() == job.get("work_mode", "").lower()]

    if hasattr(job_type, "default"):
        job_type = job_type.default
    if job_type and str(job_type).lower() != "all":
        jobs = [job for job in jobs if str(job_type).lower() == job.get("job_type", "").lower()]

    if hasattr(sort, "default"):
        sort = sort.default

    if sort == "newest":
        jobs = sorted(jobs, key=lambda item: item.get("posted_at", ""), reverse=True)
    elif sort == "salary":
        jobs = sorted(jobs, key=lambda item: item.get("salary", ""), reverse=True)

    return {"jobs": jobs, "count": len(jobs)}


@router.get("/jobs/recommended")
async def get_recommended_jobs(user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(_get_user_key(user_id))
    if not profile:
        return {"jobs": [], "message": "Upload your resume to discover jobs matched to your skills and experience."}

    jobs_response = await get_jobs(user_id=user_id)
    jobs = jobs_response.get("jobs", [])
    return {"jobs": jobs, "count": len(jobs)}


@router.get("/jobs/{job_id}")
async def get_job_detail(job_id: str, user_id: str = Depends(require_user_id)):
    for job in JOB_SAMPLE:
        if job["id"] == job_id:
            profile = get_resume_for_user(_get_user_key(user_id))
            details = dict(job)
            if profile:
                details["match"] = _job_score(profile, job)
            else:
                details["match"] = {"match_score": 0, "matching_skills": [], "missing_skills": []}
            return details
    raise HTTPException(status_code=404, detail="Job not found")


@router.get("/jobs/{job_id}/match")
async def get_job_match(job_id: str, user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(_get_user_key(user_id))
    if not profile:
        raise HTTPException(status_code=404, detail="Upload a resume before checking match details.")
    for job in JOB_SAMPLE:
        if job["id"] == job_id:
            return _job_score(profile, job)
    raise HTTPException(status_code=404, detail="Job not found")


@router.post("/jobs/{job_id}/save")
async def save_job(job_id: str, user_id: str = Depends(require_user_id)):
    save_job_for_user(_get_user_key(user_id), job_id)
    return {"message": "Job saved successfully", "job_id": job_id}


@router.delete("/jobs/{job_id}/save")
async def unsave_job(job_id: str, user_id: str = Depends(require_user_id)):
    remove_saved_job_for_user(_get_user_key(user_id), job_id)
    return {"message": "Job removed from saved jobs", "job_id": job_id}


@router.get("/saved-jobs")
async def get_saved_jobs(user_id: str = Depends(require_user_id)):
    saved_job_ids = get_saved_jobs_for_user(_get_user_key(user_id))
    saved_jobs = []
    for job in JOB_SAMPLE:
        if job["id"] in saved_job_ids:
            profile = get_resume_for_user(_get_user_key(user_id))
            enriched = dict(job)
            if profile:
                enriched["match"] = _job_score(profile, job)
            saved_jobs.append(enriched)
    return {"jobs": saved_jobs, "count": len(saved_jobs)}


@router.post("/jobs/{job_id}/apply-click")
async def track_application_click(job_id: str, user_id: str = Depends(require_user_id)):
    key = _get_user_key(user_id)
    add_application_for_user(key, job_id, "clicked")
    return {"message": "Application click recorded", "job_id": job_id}


@router.get("/applications")
async def list_applications(user_id: str = Depends(require_user_id)):
    return {"applications": get_applications_for_user(_get_user_key(user_id))}


@router.post("/applications")
async def create_application(
    job_id: str = "",
    status: str = "saved",
    user_id: str = Depends(require_user_id),
):
    key = _get_user_key(user_id)
    add_application_for_user(key, job_id, status)
    return {"message": "Application status saved", "job_id": job_id}


@router.put("/applications/{application_id}")
async def update_application(
    application_id: str,
    status: str,
    user_id: str = Depends(require_user_id),
):
    key = _get_user_key(user_id)
    updated = update_application_for_user(key, application_id, status)
    if not updated:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"message": "Application updated", "status": status}
