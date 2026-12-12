import re
from typing import Any, Dict, Iterable, List, Set


COMMON_SKILLS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "react", "node",
    "fastapi", "sql", "postgresql", "mysql", "mongodb", "aws", "azure", "docker",
    "kubernetes", "machine learning", "data analysis", "tableau", "power bi",
    "pandas", "numpy", "scikit-learn", "html", "css", "tailwind", "rest api",
    "git", "problem solving", "communication", "leadership", "testing", "api design"
}

STOP_WORDS = {
    "the", "and", "for", "with", "from", "into", "your", "this", "that",
    "will", "have", "about", "using", "work", "role", "skills", "experience",
    "resume", "candidate", "developer", "engineer", "team", "project", "projects",
    "strong", "excellent", "job", "description", "want", "need", "across", "build",
    "related", "required", "preferred", "using", "based", "through", "across"
}


def _normalize(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().lower()


def _tokenize(text: str) -> Set[str]:
    clean = re.sub(r"[^a-z0-9\s+\-]", " ", (text or "").lower())
    words = re.findall(r"[a-z0-9][a-z0-9+\-]{1,}", clean)
    tokens = {word for word in words if len(word) > 2 and word not in STOP_WORDS}
    return tokens


def _resume_text_from_profile(profile: Dict[str, Any]) -> str:
    chunks = [
        profile.get("name") or "",
        profile.get("summary") or "",
        profile.get("email") or "",
        profile.get("phone") or "",
        " ".join(profile.get("skills") or []),
        " ".join(profile.get("education") or []),
        " ".join(profile.get("projects") or []),
        " ".join(profile.get("certifications") or []),
        " ".join(profile.get("target_roles") or []),
    ]
    return "\n".join(part for part in chunks if part)


def _extract_skill_matches(profile: Dict[str, Any], job_description: str) -> Dict[str, List[str]]:
    clean = _normalize(job_description)
    profile_skills = {str(skill).lower().strip() for skill in (profile.get("skills") or [])}

    job_terms = set()
    for skill in COMMON_SKILLS:
        if skill in clean:
            job_terms.add(skill)
    job_terms |= _tokenize(clean)

    matching = sorted(profile_skills & job_terms)
    missing = sorted(job_terms - profile_skills)
    return {
        "matching_skills": matching[:12],
        "missing_skills": missing[:12],
    }


def _score_structure(profile: Dict[str, Any]) -> Dict[str, Any]:
    checks = {
        "name": bool(profile.get("name") and profile.get("name") != "Career Candidate"),
        "email": bool(profile.get("email")),
        "phone": bool(profile.get("phone")),
        "skills": bool(profile.get("skills")),
        "education": bool(profile.get("education")),
        "projects": bool(profile.get("projects")),
        "certifications": bool(profile.get("certifications")),
        "target_roles": bool(profile.get("target_roles")),
    }
    completed = sum(1 for value in checks.values() if value)
    percentage = round(completed / len(checks) * 100)
    return {"score": percentage, "details": checks}


def _score_experience(profile: Dict[str, Any]) -> int:
    years = float(profile.get("experience_years") or 0)
    if years >= 3:
        return 100
    if years >= 1:
        return 70
    if years >= 0.5:
        return 50
    return 35 if profile.get("projects") else 20


def _score_education(profile: Dict[str, Any]) -> int:
    education = profile.get("education") or []
    if not education:
        return 40
    text = " ".join(str(item) for item in education).lower()
    if any(token in text for token in ["b.tech", "be", "bachelor", "b.e", "bsc", "m.tech", "mba", "masters"]):
        return 100
    return 70


def _score_projects(profile: Dict[str, Any]) -> int:
    if not profile.get("projects"):
        return 35
    return min(100, 35 + len(profile.get("projects", [])) * 20)


def calculate_ats_score(profile: Dict[str, Any], job_description: str = "") -> Dict[str, Any]:
    resume_text = _resume_text_from_profile(profile)
    if not resume_text:
        raise ValueError("Resume profile is empty. Upload a resume first.")

    job_desc = job_description or ""
    job_tokens = _tokenize(job_desc)
    profile_tokens = _tokenize(resume_text)
    matched_keywords = sorted(job_tokens & profile_tokens)
    missing_keywords = sorted(job_tokens - profile_tokens)

    skill_match = _extract_skill_matches(profile, job_desc)
    structure = _score_structure(profile)

    keyword_score = round((len(matched_keywords) / max(len(job_tokens), 1)) * 100)
    skill_score = round((len(skill_match["matching_skills"]) / max(len(skill_match["matching_skills"]) + len(skill_match["missing_skills"]) or 1, 1)) * 100)
    experience_score = _score_experience(profile)
    education_score = _score_education(profile)
    project_score = _score_projects(profile)

    overall_score = round(
        (keyword_score * 0.30)
        + (structure["score"] * 0.25)
        + (skill_score * 0.20)
        + (experience_score * 0.10)
        + (education_score * 0.10)
        + (project_score * 0.05)
    )

    suggestions: List[str] = []
    if skill_match["missing_skills"]:
        suggestions.append(
            f"Add experience with: {', '.join(skill_match['missing_skills'][:4])}."
        )
    if not profile.get("projects"):
        suggestions.append("Add 2-3 measurable project examples with outcomes and technologies used.")
    if not profile.get("education"):
        suggestions.append("Include education details, degree titles, and graduation years.")
    if not profile.get("summary"):
        suggestions.append("Add a concise professional summary highlighting your strongest strengths and target role.")
    if not suggestions:
        suggestions.append("Your resume is already strong; keep tailoring keywords to the exact role description.")

    return {
        "score": max(0, min(100, overall_score)),
        "components": {
            "keyword_relevance": keyword_score,
            "resume_structure": structure["score"],
            "skill_match": skill_score,
            "experience_relevance": experience_score,
            "education_relevance": education_score,
            "project_relevance": project_score,
        },
        "matching_skills": skill_match["matching_skills"],
        "missing_skills": skill_match["missing_skills"],
        "matched_keywords": matched_keywords[:12],
        "missing_keywords": missing_keywords[:12],
        "suggestions": suggestions[:5],
        "resume_text_length": len(resume_text),
        "job_description_length": len(job_desc),
        "method": "Transparent ATS-style heuristic using profile content versus job description keywords.",
    }
