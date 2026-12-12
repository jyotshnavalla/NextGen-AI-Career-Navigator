from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parents[3]
LEGACY_MODEL_PATH = ROOT_DIR / "CareerTwin_AI" / "models" / "ml_pipeline_xgboost_20250619_172840.pkl"
LEGACY_MODEL_DIR = ROOT_DIR / "CareerTwin_AI" / "models"


@lru_cache(maxsize=1)
def load_legacy_predictor() -> Any:
    if not LEGACY_MODEL_PATH.exists():
        raise FileNotFoundError(f"Legacy model not found: {LEGACY_MODEL_PATH}")

    try:
        sys.path.insert(0, str(LEGACY_MODEL_DIR))
        from production_predictor import ResumeJobFitPredictor
    except Exception as exc:  # pragma: no cover - depends on legacy environment
        raise RuntimeError(
            "Unable to import the original CareerTwin_AI predictor. Check the trained model and dependencies."
        ) from exc

    return ResumeJobFitPredictor(str(LEGACY_MODEL_PATH))


def predict_resume_job_fit(resume_text: str, job_description: str) -> Dict[str, Any]:
    if not resume_text or not job_description:
        raise ValueError("Both resume text and job description are required for prediction.")

    predictor = load_legacy_predictor()
    result = predictor.predict(resume_text=resume_text, job_description=job_description)
    return {
        "prediction": result.get("prediction"),
        "confidence": float(result.get("confidence", 0.0)),
        "probabilities": {
            key: float(value)
            for key, value in (result.get("probabilities") or {}).items()
        },
        "model_path": str(LEGACY_MODEL_PATH),
        "source": "CareerTwin_AI legacy XGBoost model",
    }
