"""Слой работы с зашифрованной PostgreSQL (AES-256-GCM) для Личного кабинета ученика."""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import os
import secrets
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.crypto import blind_index, decrypt_text, encrypt_text, encryption_info, hash_session_token

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_DATABASE_URL = "postgresql://pyai_user:pyai_password@127.0.0.1:5433/pyai_academy"
SESSION_TTL_DAYS = 30

_pool: ConnectionPool | None = None


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


def get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            conninfo=get_database_url(),
            min_size=1,
            max_size=10,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def init_db() -> dict[str, Any]:
    """Инициализирует зашифрованную схему PostgreSQL (идемпотентно) и возвращает статус."""
    schema_sql = (Path(__file__).resolve().parent / "schema.sql").read_text(encoding="utf-8")
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
            cur.execute("SELECT current_database() AS db, version() AS ver")
            info = cur.fetchone()
        conn.commit()
    return {
        "connected": True,
        "database": info["db"] if info else "pyai_academy",
        "version": (info["ver"].split(",")[0] if info and info.get("ver") else "PostgreSQL"),
        "encryption": encryption_info(),
    }


def get_db_status() -> dict[str, Any]:
    try:
        pool = get_pool()
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database() AS db, version() AS ver")
                info = cur.fetchone()
        return {
            "connected": True,
            "database": info["db"] if info else "pyai_academy",
            "version": (info["ver"].split(",")[0] if info and info.get("ver") else "PostgreSQL"),
            "encryption": encryption_info(),
        }
    except Exception as exc:
        return {
            "connected": False,
            "database": None,
            "version": None,
            "encryption": encryption_info(),
            "error": str(exc),
        }


# --- Безопасное хэширование паролей (scrypt + случайная соль) ---

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"scrypt${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, salt, hex_dk = stored_hash.split("$", 2)
        if scheme != "scrypt":
            return False
        candidate = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt.encode("utf-8"),
            n=16384,
            r=8,
            p=1,
            dklen=32,
        ).hex()
        return hmac.compare_digest(candidate, hex_dk)
    except Exception:
        return False


def _serialize_user(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "email": decrypt_text(row["email_enc"]),
        "username": decrypt_text(row["username_enc"]),
        "full_name": decrypt_text(row["full_name_enc"]),
        "bio": decrypt_text(row["bio_enc"]),
        "goal_track": decrypt_text(row["goal_track_enc"]),
        "daily_goal_tasks": int(row["daily_goal_tasks"]),
        "created_at": row["created_at"].isoformat() if row.get("created_at") else None,
        "updated_at": row["updated_at"].isoformat() if row.get("updated_at") else None,
    }


# --- Пользователи и сессии ---

def create_user(
    email: str,
    password: str,
    full_name: str,
    username: str | None = None,
    goal_track: str = "Полный маршрут: Python -> ML -> LLM",
    daily_goal_tasks: int = 3,
) -> dict[str, Any]:
    norm_email = email.strip().lower()
    e_hash = blind_index(norm_email)
    uname = (username or norm_email.split("@")[0]).strip()[:64]
    pw_hash = hash_password(password)
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE email_hash = %s", (e_hash,))
            if cur.fetchone():
                raise ValueError("Пользователь с таким email уже зарегистрирован")
            cur.execute(
                """
                INSERT INTO users (
                    email_hash, email_enc, username_enc, full_name_enc,
                    bio_enc, goal_track_enc, daily_goal_tasks, password_hash
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, email_enc, username_enc, full_name_enc, bio_enc,
                          goal_track_enc, daily_goal_tasks, created_at, updated_at
                """,
                (
                    e_hash,
                    encrypt_text(norm_email),
                    encrypt_text(uname),
                    encrypt_text(full_name.strip()),
                    encrypt_text(""),
                    encrypt_text(goal_track.strip()),
                    daily_goal_tasks,
                    pw_hash,
                ),
            )
            user = cur.fetchone()
            cur.execute(
                "INSERT INTO user_progress (user_id, last_lesson_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (user["id"], "m01_l01"),
            )
        conn.commit()
    return _serialize_user(user)


def authenticate_user(email: str, password: str) -> dict[str, Any] | None:
    e_hash = blind_index(email)
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, email_enc, username_enc, full_name_enc, bio_enc, goal_track_enc,
                       daily_goal_tasks, password_hash, created_at, updated_at
                FROM users WHERE email_hash = %s
                """,
                (e_hash,),
            )
            row = cur.fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        return None
    return _serialize_user(row)


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(48)
    t_hash = hash_session_token(token)
    expires_at = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=SESSION_TTL_DAYS)
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (%s, %s, %s)",
                (t_hash, user_id, expires_at),
            )
        conn.commit()
    return token


def delete_session(token: str) -> None:
    t_hash = hash_session_token(token)
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM sessions WHERE token_hash = %s", (t_hash,))
        conn.commit()


def get_user_by_session(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    t_hash = hash_session_token(token)
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT u.id, u.email_enc, u.username_enc, u.full_name_enc, u.bio_enc, u.goal_track_enc,
                       u.daily_goal_tasks, u.created_at, u.updated_at
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = %s AND s.expires_at > NOW()
                """,
                (t_hash,),
            )
            row = cur.fetchone()
    return _serialize_user(row) if row else None


def update_user_profile(
    user_id: int,
    full_name: str,
    username: str,
    bio: str,
    goal_track: str,
    daily_goal_tasks: int,
) -> dict[str, Any]:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE users
                SET full_name_enc = %s,
                    username_enc = %s,
                    bio_enc = %s,
                    goal_track_enc = %s,
                    daily_goal_tasks = %s,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING id, email_enc, username_enc, full_name_enc, bio_enc,
                          goal_track_enc, daily_goal_tasks, created_at, updated_at
                """,
                (
                    encrypt_text(full_name.strip()),
                    encrypt_text(username.strip()),
                    encrypt_text(bio.strip()),
                    encrypt_text(goal_track.strip()),
                    daily_goal_tasks,
                    user_id,
                ),
            )
            row = cur.fetchone()
        conn.commit()
    return _serialize_user(row)


def change_user_password(user_id: int, current_password: str, new_password: str) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT password_hash FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            if not row or not verify_password(current_password, row["password_hash"]):
                raise ValueError("Неверный текущий пароль")
            cur.execute(
                "UPDATE users SET password_hash = %s, updated_at = NOW() WHERE id = %s",
                (hash_password(new_password), user_id),
            )
        conn.commit()


# --- Синхронизация прогресса, зашифрованных черновиков и попыток ---

def load_user_state(user_id: int) -> dict[str, Any]:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT last_lesson_id FROM user_progress WHERE user_id = %s", (user_id,))
            prog = cur.fetchone()

            cur.execute("SELECT task_id, code_enc FROM task_drafts WHERE user_id = %s", (user_id,))
            drafts = {r["task_id"]: decrypt_text(r["code_enc"]) for r in cur.fetchall()}

            cur.execute(
                "SELECT task_id, solved, quiz_choice, hints_opened FROM task_solutions WHERE user_id = %s",
                (user_id,),
            )
            solved_tasks: dict[str, bool] = {}
            quiz_answers: dict[str, int] = {}
            hints_opened: dict[str, int] = {}
            for r in cur.fetchall():
                if r["solved"]:
                    solved_tasks[r["task_id"]] = True
                if r["quiz_choice"] is not None:
                    quiz_answers[r["task_id"]] = int(r["quiz_choice"])
                if r["hints_opened"] and int(r["hints_opened"]) > 0:
                    hints_opened[r["task_id"]] = int(r["hints_opened"])

            cur.execute(
                """
                SELECT task_id, lesson_id, task_type, passed, created_at
                FROM attempt_history
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT 200
                """,
                (user_id,),
            )
            attempts = [
                {
                    "taskId": r["task_id"],
                    "lessonId": r["lesson_id"],
                    "type": r["task_type"],
                    "passed": bool(r["passed"]),
                    "timestamp": r["created_at"].isoformat(),
                }
                for r in reversed(cur.fetchall())
            ]

    return {
        "lastLessonId": prog["last_lesson_id"] if prog else None,
        "drafts": drafts,
        "solvedTasks": solved_tasks,
        "quizAnswers": quiz_answers,
        "hintsOpened": hints_opened,
        "attempts": attempts,
    }


def save_last_lesson(user_id: int, lesson_id: str) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_progress (user_id, last_lesson_id, updated_at)
                VALUES (%s, %s, NOW())
                ON CONFLICT (user_id)
                DO UPDATE SET last_lesson_id = EXCLUDED.last_lesson_id, updated_at = NOW()
                """,
                (user_id, lesson_id),
            )
        conn.commit()


def save_draft(user_id: int, task_id: str, code: str) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO task_drafts (user_id, task_id, code_enc, updated_at)
                VALUES (%s, %s, %s, NOW())
                ON CONFLICT (user_id, task_id)
                DO UPDATE SET code_enc = EXCLUDED.code_enc, updated_at = NOW()
                """,
                (user_id, task_id, encrypt_text(code)),
            )
        conn.commit()


def save_hints(user_id: int, task_id: str, hints_opened: int) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO task_solutions (user_id, task_id, task_type, solved, hints_opened, updated_at)
                VALUES (%s, %s, 'code', FALSE, %s, NOW())
                ON CONFLICT (user_id, task_id)
                DO UPDATE SET hints_opened = GREATEST(task_solutions.hints_opened, EXCLUDED.hints_opened),
                              updated_at = NOW()
                """,
                (user_id, task_id, hints_opened),
            )
        conn.commit()


def record_attempt(
    user_id: int,
    task_id: str,
    lesson_id: str,
    task_type: str,
    passed: bool,
    quiz_choice: int | None = None,
    duration_ms: int = 0,
) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO attempt_history (user_id, task_id, lesson_id, task_type, passed, duration_ms)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user_id, task_id, lesson_id, task_type, passed, duration_ms),
            )
            cur.execute(
                """
                INSERT INTO task_solutions (user_id, task_id, task_type, solved, quiz_choice, solved_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, CASE WHEN %s THEN NOW() ELSE NULL END, NOW())
                ON CONFLICT (user_id, task_id)
                DO UPDATE SET
                    solved = task_solutions.solved OR EXCLUDED.solved,
                    quiz_choice = COALESCE(EXCLUDED.quiz_choice, task_solutions.quiz_choice),
                    solved_at = COALESCE(task_solutions.solved_at, EXCLUDED.solved_at),
                    updated_at = NOW()
                """,
                (user_id, task_id, task_type, passed, quiz_choice, passed),
            )
        conn.commit()


def import_guest_state(user_id: int, guest_state: dict[str, Any], task_types: dict[str, str]) -> None:
    last_lesson = guest_state.get("lastLessonId")
    if isinstance(last_lesson, str) and last_lesson:
        save_last_lesson(user_id, last_lesson)

    drafts = guest_state.get("drafts") or {}
    if isinstance(drafts, dict):
        for tid, code in drafts.items():
            if isinstance(tid, str) and isinstance(code, str):
                save_draft(user_id, tid, code)

    hints = guest_state.get("hintsOpened") or {}
    if isinstance(hints, dict):
        for tid, cnt in hints.items():
            if isinstance(tid, str) and isinstance(cnt, int) and cnt > 0:
                save_hints(user_id, tid, cnt)

    solved = guest_state.get("solvedTasks") or {}
    q_ans = guest_state.get("quizAnswers") or {}
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            all_tids = set(solved.keys()) | set(q_ans.keys())
            for tid in all_tids:
                ttype = task_types.get(tid, "quiz" if tid in q_ans else "code")
                is_solved = bool(solved.get(tid, False))
                qc = q_ans.get(tid) if isinstance(q_ans.get(tid), int) else None
                cur.execute(
                    """
                    INSERT INTO task_solutions (user_id, task_id, task_type, solved, quiz_choice, solved_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, CASE WHEN %s THEN NOW() ELSE NULL END, NOW())
                    ON CONFLICT (user_id, task_id)
                    DO UPDATE SET
                        solved = task_solutions.solved OR EXCLUDED.solved,
                        quiz_choice = COALESCE(EXCLUDED.quiz_choice, task_solutions.quiz_choice),
                        solved_at = COALESCE(task_solutions.solved_at, EXCLUDED.solved_at),
                        updated_at = NOW()
                    """,
                    (user_id, tid, ttype, is_solved, qc, is_solved),
                )
            for att in (guest_state.get("attempts") or [])[-50:]:
                if isinstance(att, dict) and att.get("taskId") and att.get("lessonId"):
                    cur.execute(
                        """
                        INSERT INTO attempt_history (user_id, task_id, lesson_id, task_type, passed)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            user_id,
                            str(att["taskId"]),
                            str(att["lessonId"]),
                            "quiz" if att.get("type") == "quiz" else "code",
                            bool(att.get("passed", False)),
                        ),
                    )
        conn.commit()


def reset_user_progress(user_id: int) -> None:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM task_drafts WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM task_solutions WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM attempt_history WHERE user_id = %s", (user_id,))
            cur.execute(
                "UPDATE user_progress SET last_lesson_id = 'm01_l01', updated_at = NOW() WHERE user_id = %s",
                (user_id,),
            )
        conn.commit()


def get_account_analytics(user_id: int) -> dict[str, Any]:
    pool = get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM task_drafts WHERE user_id = %s", (user_id,))
            drafts_cnt = int(cur.fetchone()["cnt"])

            cur.execute(
                """
                SELECT
                    COUNT(*) FILTER (WHERE solved AND task_type = 'code') AS solved_code,
                    COUNT(*) FILTER (WHERE solved AND task_type = 'quiz') AS solved_quiz,
                    COALESCE(SUM(hints_opened), 0) AS total_hints
                FROM task_solutions
                WHERE user_id = %s
                """,
                (user_id,),
            )
            sol = cur.fetchone()

            cur.execute(
                """
                SELECT
                    COUNT(*) AS total_attempts,
                    COUNT(*) FILTER (WHERE passed) AS passed_attempts,
                    COUNT(DISTINCT DATE(created_at)) AS active_days
                FROM attempt_history
                WHERE user_id = %s
                """,
                (user_id,),
            )
            att = cur.fetchone()

            cur.execute(
                """
                SELECT DISTINCT DATE(created_at AT TIME ZONE 'UTC') AS d
                FROM attempt_history
                WHERE user_id = %s
                ORDER BY d DESC
                """,
                (user_id,),
            )
            days = [r["d"] for r in cur.fetchall()]

    streak = 0
    if days:
        today = dt.datetime.now(dt.timezone.utc).date()
        expected = today if days[0] == today else (today - dt.timedelta(days=1) if days[0] == today - dt.timedelta(days=1) else None)
        if expected is not None:
            for d in days:
                if d == expected:
                    streak += 1
                    expected = expected - dt.timedelta(days=1)
                else:
                    break

    total_att = int(att["total_attempts"])
    passed_att = int(att["passed_attempts"])
    return {
        "drafts_saved": drafts_cnt,
        "solved_code": int(sol["solved_code"]),
        "solved_quiz": int(sol["solved_quiz"]),
        "total_hints_used": int(sol["total_hints"]),
        "total_attempts": total_att,
        "passed_attempts": passed_att,
        "success_rate_pct": round(100.0 * passed_att / total_att, 1) if total_att else 0.0,
        "active_days": int(att["active_days"]),
        "streak_days": streak,
    }
