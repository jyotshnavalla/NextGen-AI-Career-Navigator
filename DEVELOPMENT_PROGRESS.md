# CareerTwin AI Development Progress

## Phase 1: Audit of the existing model

The original project in `CareerTwin_AI/` contains a resume-job fit prediction pipeline that is still preserved and not overwritten.

### Original model
- File: `CareerTwin_AI/models/production_predictor.py`
- File: `CareerTwin_AI/src/fit_classifier.py`
- Model artifact: `CareerTwin_AI/models/ml_pipeline_xgboost_20250619_172840.pkl`

### Model architecture
- XGBoost classifier trained for resume-job fit prediction.
- Uses text preprocessing and TF-IDF features for resume and job description inputs.
- Uses a configured feature matrix aligned to training columns.
- Returns a predicted class, confidence, and per-class probabilities.
- Keeps the original model for compatibility and rollback.

### Observed implementation details
- `ResumeJobFitPredictor` loads a serialized pipeline with:
  - `model`
  - `vectorizers`
  - `label_encoder`
  - `feature_columns`
  - `target_names`
- The pipeline expects text-based inputs for resume and job description.
- The model is intentionally preserved as a compatibility layer for future resume/job scoring enhancement work.

## Phase 2: Stabilized active application state

The current workspace has a functioning frontend and backend for a stable local MVP flow.

### Completed and validated
- White-screen React issue fixed.
- Vite app renders successfully.
- FastAPI backend starts and serves APIs.
- Resume upload flow exists and parses sample resume text.
- Candidate profile extraction produces skills and profile fields.
- Job recommendation engine returns personalized job matches.
- Dashboard includes resume upload and Find Jobs navigation.
- Production frontend build succeeds.

### Files involved
- Frontend: `app/src/App.tsx`
- Frontend: `app/src/pages/FindJobs.tsx`
- Backend: `backend/app/main.py`
- Backend: `backend/app/routers/jobs.py`
- Backend: `backend/app/routers/aptitude.py`

## Phase 3: Remaining scope

The full enterprise platform described in the prompt remains a larger multi-phase build. The following features are not fully implemented yet and remain out of scope for this stable checkpoint:

- PostgreSQL + SQLAlchemy + Alembic user database and migrations
- Login/register flows with password hashing and real auth
- Full multi-user authorization and resume isolation
- Real Adzuna/Lever/Greenhouse live APIs
- Full ATS scoring report generator and resume comparison engine
- Market course recommendation engine with verified URLs
- Coding arena / Judge0 integration
- Mock interviews and company-specific assessment banks
- Persistent user progression outside sample JSON-backed local storage

## Current status

This project is in a stable local development phase with working frontend + backend + resume and job recommendation flows. It retains the original CareerTwin AI model in its original directory and integrates new functionality around it without destroying the original project.
