# NextGen AI Career Navigator Features Status

## Completed features

- Working React + Vite frontend shell with navigation
- FastAPI backend running locally on `http://127.0.0.1:8000`
- Login and registration screens with validated inputs, visible errors, and persistent login across refresh
- Passwords stored as individually salted PBKDF2 hashes; random expiring sessions are stored hashed and can be revoked on sign-out
- User-specific API access for resumes, dashboard metrics, ATS history, quiz attempts, saved jobs, applications, and learning progress
- Resume upload and profile extraction for PDF/DOCX/TXT in the backend
- Candidate profile persistence to SQLite via `backend/app/db.py`
- Dashboard summary with calculated readiness metrics
- Aptitude quiz flow with timer, randomization, scoring, explanations, and persistence
- Technical quiz flow with category selection, randomized MCQs, explanations, and scoring
- Coding practice page with editor, language selection, problem cards, and practice-only safety message
- Mock interview practice page with prompt selection and feedback scoring
- Job discovery page with filters, match score, saved jobs, and application tracking click flow
- Role-based skill-gap analysis that compares extracted resume skills against selectable role requirements, with matching/missing skills and courses mapped to those gaps
- Learning paths page with course progress tracking and saved progress in account-scoped SQLite records
- Original project directory `CareerTwin_AI/` preserved and not overwritten

## Incomplete or partially implemented features

- Real ATS scoring is implemented as a heuristic analysis, but not a full ATS parser against a live employer job description system
- Original XGBoost model is preserved in `CareerTwin_AI/models/ml_pipeline_xgboost_20250619_172840.pkl`, but it is not yet connected to the production backend as the app's main decision engine
- Jobs remain primarily sample/demo data rather than a real live-source aggregator
- Placeholders still exist in some sample job URLs and are not fully replaced with live, job-specific application pages
- Code execution is practice-only and not connected to a real Judge0 service
- Mock interviews are text-based and do not use a live AI evaluator
- Skill-gap results are based on extracted skills and a curated role-skill catalog; they are transparent rules, not an ML prediction
- Authentication is suitable for the local prototype; before public production deployment, use HTTPS, configure operational security controls, and review browser token-storage policy

## External API requirements

- Real job-source integrations would require valid API keys and board access for:
  - Remotive
  - Arbeitnow
  - Greenhouse public job boards
  - Lever public job boards
  - Adzuna (when API credentials are configured)
- Judge0 or another sandbox service is required for real code execution without unsafe direct execution in FastAPI
- Any future live AI evaluation for mock interviews would require a dedicated LLM or scoring service

## Errors encountered during implementation

- Initial frontend build failed because the Node toolchain was not available on PATH
- Initial `npm` execution was blocked by powershell execution policy, so the direct `npm.cmd` path had to be used
- The dashboard route originally crashed because course progress values were read before being set
- Some navigation items in the frontend were only present as UI labels without actual page components; they were completed by adding dedicated pages

## Actual test results

### Frontend
- `npm run build` in `app/` succeeded.
- Frontend served successfully on `http://127.0.0.1:5173/`.

### Backend
- FastAPI health endpoint responded successfully at `http://127.0.0.1:8000/api/health`.
- Technical quiz route responded with valid question data.
- Dashboard summary route responded with real profile/metrics data.
- Jobs route responded with structured job records.
- Learning path route responded with course recommendations and progress data.

### Model preservation
- Original model artifact still exists in `CareerTwin_AI/models/ml_pipeline_xgboost_20250619_172840.pkl`.
- The original project at `CareerTwin_AI/` was not overwritten or replaced.

## Exact commands to start the application

Frontend:

```powershell
$env:Path = "C:\Program Files\nodejs;" + $env:Path
cd C:\Users\DELL\CareerTwin-Workspace\app
npm run dev -- --host 0.0.0.0 --port 5173
```

Backend:

```powershell
cd C:\Users\DELL\CareerTwin-Workspace\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Combined helper script already provided:

```powershell
C:\Users\DELL\CareerTwin-Workspace\start-careertwin.ps1
```
