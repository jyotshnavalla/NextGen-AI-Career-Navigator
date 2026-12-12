import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "careertwin.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS auth_sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS resumes (
                user_id TEXT PRIMARY KEY,
                source_file TEXT,
                profile_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS saved_jobs (
                user_id TEXT NOT NULL,
                job_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, job_id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                job_id TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_progress (
                user_id TEXT NOT NULL,
                course_id TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed')),
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, course_id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ats_scores (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                job_description TEXT,
                score INTEGER NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                questions_answered INTEGER NOT NULL DEFAULT 0,
                duration_seconds INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        attempt_columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(quiz_attempts)")
        }
        if "questions_answered" not in attempt_columns:
            conn.execute(
                "ALTER TABLE quiz_attempts ADD COLUMN questions_answered INTEGER NOT NULL DEFAULT 0"
            )


def _password_hash(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"


def _password_matches(password: str, stored_hash: str) -> bool:
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            _, salt_hex, digest_hex = stored_hash.split("$", 2)
            expected = bytes.fromhex(digest_hex)
            actual = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 310_000
            )
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(actual, expected)

    # Keep accounts created by the original local prototype usable.
    legacy_salt = os.environ.get("CAREERTWIN_SECRET", "careertwin-local-dev").encode("utf-8")
    legacy_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), legacy_salt, 100_000
    ).hex()
    return hmac.compare_digest(legacy_hash, stored_hash)


def register_user(email: str, password: str, full_name: Optional[str] = None) -> Dict[str, Any]:
    email = (email or "").strip().lower()
    if not email or not password:
        raise ValueError("Email and password are required.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")

    init_db()
    with _connect() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise ValueError("An account with this email already exists.")

        user_id = uuid.uuid4().hex
        created_at = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO users (id, email, full_name, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, email, full_name or "Career Candidate", _password_hash(password), created_at),
        )
        user = conn.execute("SELECT id, email, full_name, created_at FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(user)


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    email = (email or "").strip().lower()
    if not email or not password:
        return None

    init_db()
    with _connect() as conn:
        user = conn.execute(
            "SELECT id, email, full_name, password_hash, created_at FROM users WHERE email = ?",
            (email,),
        ).fetchone()
        if user and _password_matches(password, user["password_hash"]):
            if not user["password_hash"].startswith("pbkdf2_sha256$"):
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (_password_hash(password), user["id"]),
                )
            return {key: user[key] for key in ("id", "email", "full_name", "created_at")}
    return None


def create_auth_session(user_id: str, lifetime_hours: int = 24 * 30) -> Dict[str, str]:
    if not user_id:
        raise ValueError("User id is required.")
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    created_at = datetime.now(timezone.utc)
    expires_at = created_at + timedelta(hours=lifetime_hours)
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO auth_sessions (token_hash, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (token_hash, user_id, expires_at.isoformat(), created_at.isoformat()),
        )
    return {"access_token": token, "expires_at": expires_at.isoformat()}


def get_user_for_auth_session(token: str) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc).isoformat()
    init_db()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT users.id, users.email, users.full_name, users.created_at,
                   auth_sessions.expires_at
            FROM auth_sessions
            JOIN users ON users.id = auth_sessions.user_id
            WHERE auth_sessions.token_hash = ?
            """,
            (token_hash,),
        ).fetchone()
        if row and row["expires_at"] <= now:
            conn.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))
            return None
    return dict(row) if row else None


def revoke_auth_session(token: str) -> None:
    if not token:
        return
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    init_db()
    with _connect() as conn:
        conn.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    if not user_id:
        return None
    init_db()
    with _connect() as conn:
        user = conn.execute(
            "SELECT id, email, full_name, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    return dict(user) if user else None


def save_resume_for_user(user_id: str, profile: Dict[str, Any], source_file: str) -> Dict[str, Any]:
    if not user_id:
        raise ValueError("User id is required.")
    init_db()
    payload = dict(profile)
    payload["source_file"] = source_file
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO resumes (user_id, source_file, profile_json, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET source_file = excluded.source_file,
                          profile_json = excluded.profile_json,
                          updated_at = excluded.updated_at
            """,
            (user_id, source_file, json.dumps(payload, ensure_ascii=False), payload["updated_at"]),
        )
    return payload


def get_resume_for_user(user_id: str) -> Optional[Dict[str, Any]]:
    if not user_id:
        return None
    init_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT profile_json FROM resumes WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    if not row:
        return None
    return json.loads(row["profile_json"])


def delete_resume_for_user(user_id: str) -> bool:
    if not user_id:
        return False
    init_db()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM resumes WHERE user_id = ?", (user_id,))
    return cursor.rowcount > 0


def get_saved_jobs_for_user(user_id: str) -> List[str]:
    if not user_id:
        return []
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT job_id FROM saved_jobs WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    return [row["job_id"] for row in rows]


def save_job_for_user(user_id: str, job_id: str) -> List[str]:
    if not user_id or not job_id:
        return get_saved_jobs_for_user(user_id or "")
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO saved_jobs (user_id, job_id, created_at) VALUES (?, ?, ?)",
            (user_id, job_id, datetime.now(timezone.utc).isoformat()),
        )
    return get_saved_jobs_for_user(user_id)


def remove_saved_job_for_user(user_id: str, job_id: str) -> List[str]:
    if not user_id:
        return []
    init_db()
    with _connect() as conn:
        conn.execute("DELETE FROM saved_jobs WHERE user_id = ? AND job_id = ?", (user_id, job_id))
    return get_saved_jobs_for_user(user_id)


def get_applications_for_user(user_id: str) -> List[Dict[str, Any]]:
    if not user_id:
        return []
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, job_id, status, created_at, updated_at FROM applications WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def save_ats_score(user_id: str, job_description: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
    if not user_id:
        raise ValueError("User id is required.")
    init_db()
    record = {
        "id": uuid.uuid4().hex,
        "user_id": user_id,
        "job_description": job_description or "",
        "score": int(analysis.get("score", 0)),
        "analysis_json": json.dumps(analysis, ensure_ascii=False),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO ats_scores (id, user_id, job_description, score, analysis_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                record["id"],
                record["user_id"],
                record["job_description"],
                record["score"],
                record["analysis_json"],
                record["created_at"],
            ),
        )
    return record


def get_ats_scores(user_id: str) -> List[Dict[str, Any]]:
    if not user_id:
        return []
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, job_description, score, analysis_json, created_at FROM ats_scores WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    results = []
    for row in rows:
        entry = dict(row)
        entry["analysis"] = json.loads(entry.pop("analysis_json"))
        results.append(entry)
    return results


def add_application_for_user(user_id: str, job_id: str, status: str = "clicked") -> Dict[str, Any]:
    if not user_id or not job_id:
        raise ValueError("User id and job id are required.")
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "id": uuid.uuid4().hex,
        "user_id": user_id,
        "job_id": job_id,
        "status": status,
        "created_at": now,
        "updated_at": now,
    }
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO applications (id, user_id, job_id, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (record["id"], record["user_id"], record["job_id"], record["status"], record["created_at"], record["updated_at"]),
        )
    return record


def update_application_for_user(user_id: str, job_id: str, status: str) -> Dict[str, Any]:
    if not user_id or not job_id:
        raise ValueError("User id and job id are required.")
    now = datetime.now(timezone.utc).isoformat()
    init_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT id FROM applications WHERE user_id = ? AND job_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id, job_id),
        ).fetchone()
        if not row:
            return add_application_for_user(user_id, job_id, status)
        conn.execute(
            "UPDATE applications SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, row["id"]),
        )
        return {"id": row["id"], "job_id": job_id, "user_id": user_id, "status": status, "updated_at": now}


def get_learning_progress(user_id: str) -> Dict[str, Dict[str, str]]:
    if not user_id:
        return {}
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT course_id, status, updated_at FROM learning_progress WHERE user_id = ?",
            (user_id,),
        ).fetchall()
    return {
        row["course_id"]: {"status": row["status"], "updated_at": row["updated_at"]}
        for row in rows
    }


def set_learning_progress(user_id: str, course_id: str, status: str) -> Dict[str, str]:
    if not user_id or not course_id:
        raise ValueError("User id and course id are required.")
    if status not in {"in_progress", "completed"}:
        raise ValueError("Status must be in_progress or completed.")

    updated_at = datetime.now(timezone.utc).isoformat()
    init_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO learning_progress (user_id, course_id, status, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, course_id)
            DO UPDATE SET status = excluded.status, updated_at = excluded.updated_at
            """,
            (user_id, course_id, status, updated_at),
        )
    return {"course_id": course_id, "status": status, "updated_at": updated_at}


def clear_learning_progress(user_id: str, course_id: str) -> bool:
    if not user_id or not course_id:
        return False
    init_db()
    with _connect() as conn:
        cursor = conn.execute(
            "DELETE FROM learning_progress WHERE user_id = ? AND course_id = ?",
            (user_id, course_id),
        )
    return cursor.rowcount > 0


def record_quiz_attempt(
    user_id: str,
    category: str,
    score: int,
    total_questions: int,
    duration_seconds: int,
    questions_answered: int,
) -> None:
    if not user_id:
        raise ValueError("User id is required.")
    if (
        not category
        or total_questions <= 0
        or not 0 <= score <= questions_answered <= total_questions
    ):
        raise ValueError("Quiz attempt data is invalid.")

    init_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO quiz_attempts
                (id, user_id, category, score, total_questions, questions_answered, duration_seconds, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                uuid.uuid4().hex,
                user_id,
                category,
                score,
                total_questions,
                questions_answered,
                max(duration_seconds, 0),
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_quiz_activity(user_id: str) -> Dict[str, Any]:
    if not user_id:
        return {
            "attempts": 0,
            "questions_practiced": 0,
            "correct_answers": 0,
            "study_seconds": 0,
            "aptitude_accuracy": 0,
            "activity_dates": [],
        }

    init_db()
    with _connect() as conn:
        totals = conn.execute(
            """
            SELECT COUNT(*) AS attempts,
                   COALESCE(SUM(questions_answered), 0) AS questions_practiced,
                   COALESCE(SUM(total_questions), 0) AS total_questions,
                   COALESCE(SUM(score), 0) AS correct_answers,
                   COALESCE(SUM(duration_seconds), 0) AS study_seconds
            FROM quiz_attempts
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
        quiz_dates = conn.execute(
            "SELECT DISTINCT substr(created_at, 1, 10) AS activity_date FROM quiz_attempts WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        learning_dates = conn.execute(
            "SELECT DISTINCT substr(updated_at, 1, 10) AS activity_date FROM learning_progress WHERE user_id = ?",
            (user_id,),
        ).fetchall()

    total_questions = int(totals["questions_practiced"])
    scored_questions = int(totals["total_questions"])
    return {
        "attempts": int(totals["attempts"]),
        "questions_practiced": total_questions,
        "correct_answers": int(totals["correct_answers"]),
        "study_seconds": int(totals["study_seconds"]),
        "aptitude_accuracy": round(int(totals["correct_answers"]) / scored_questions * 100)
        if scored_questions else 0,
        "activity_dates": sorted({
            row["activity_date"] for row in [*quiz_dates, *learning_dates]
        }),
    }
