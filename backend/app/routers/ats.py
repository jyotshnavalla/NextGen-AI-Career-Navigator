import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db import get_ats_scores, get_resume_for_user, save_ats_score
from app.routers.auth import require_user_id
from app.services.ats_service import calculate_ats_score
from app.services.model_service import predict_resume_job_fit

router = APIRouter(prefix="/api/v1/ats", tags=["ATS Resume Scoring"])


class ATSRequest(BaseModel):
    job_description: str = ""
    include_model_prediction: bool = False


@router.post("/score")
async def score_resume(payload: ATSRequest, user_id: str = Depends(require_user_id)):
    profile = get_resume_for_user(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Upload a resume before running ATS scoring.")

    analysis = calculate_ats_score(profile, payload.job_description)
    analysis["user_id"] = user_id
    analysis["job_description"] = payload.job_description

    if payload.include_model_prediction and payload.job_description:
        try:
            preview = "\n".join([
                profile.get("summary") or "",
                " ".join(profile.get("skills") or []),
                " ".join(profile.get("projects") or []),
            ])
            analysis["model_prediction"] = predict_resume_job_fit(preview, payload.job_description)
        except Exception as exc:  # pragma: no cover - fallback for unsupported legacy model
            analysis["model_prediction"] = {"error": str(exc)}

    saved = save_ats_score(user_id, payload.job_description, analysis)
    analysis["analysis_id"] = saved["id"]
    return analysis


@router.get("/history")
async def get_ats_history(user_id: str = Depends(require_user_id)):
    return {"results": get_ats_scores(user_id)}
